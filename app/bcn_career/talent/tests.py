from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core import mail
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from core.models import JobTitle, Profile, SkillProfile
from .emails import reconfirm_link
from .matching import candidates_for
from .models import CONSENT_VERSION, EmployerRole, Introduction, TalentProfile

JOIN = {
    'join': 'on', 'province': 'AB', 'job_type': 'full_time', 'work_setup': 'hybrid',
    'relocation': 'no', 'available_from': '2026-11-01', 'work_authorized': 'true',
}


def make_user(email='m@x.ca', city='Calgary'):
    u = User.objects.create_user(username=email, email=email, password='longpass123',
                                 first_name='Ada')
    Profile.objects.create(user=u, city=city, country='Canada')
    return u


def make_member(email, title='Accountant', province='AB', **kw):
    u = make_user(email)
    SkillProfile.objects.create(user=u, source='manual_entry', current_title=title,
                                extracted_skills=['Financial reporting', 'IFRS standards'])
    p = TalentProfile(user=u, province=province, work_authorized=True, **kw)
    p.opt_in()
    p.save()
    return p


def local_path(url):
    return url.replace('http://localhost:8000', '')


class OptInFlowTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.client.force_login(self.user)
        self.url = reverse('talent_opt_in')

    def test_checkbox_renders_unchecked(self):
        r = self.client.get(self.url)
        self.assertContains(r, 'id="id_join"')
        self.assertNotContains(r, 'name="join" id="id_join" checked')
        self.assertFalse(r.context['form']['join'].value())

    def test_province_prefilled_from_alberta_city(self):
        r = self.client.get(self.url)
        self.assertEqual(r.context['form']['province'].value(), 'AB')

    def test_submit_without_join_saves_nothing(self):
        data = dict(JOIN); data.pop('join')
        r = self.client.post(self.url, data)
        # Says so rather than returning quietly, which looked like joining (first-user QA, 2026-10-28)
        self.assertContains(r, 'Tick this box to join, or choose Skip for now.')
        self.assertFalse(TalentProfile.objects.filter(user=self.user).exists())

    def test_skip_redirects_and_creates_no_consent(self):
        r = self.client.post(self.url, {'skip': '1'})
        self.assertRedirects(r, reverse('results'), fetch_redirect_response=False)
        self.assertFalse(TalentProfile.objects.filter(user=self.user).exists())

    def test_join_requires_follow_up_answers(self):
        r = self.client.post(self.url, {'join': 'on'})
        self.assertEqual(r.status_code, 200)
        for f in ['province', 'job_type', 'work_setup', 'available_from', 'work_authorized']:
            self.assertIn(f, r.context['form'].errors)
        self.assertFalse(TalentProfile.objects.filter(user=self.user, opted_in=True).exists())

    def test_join_opts_in_with_consent_record(self):
        r = self.client.post(self.url, JOIN)
        self.assertRedirects(r, reverse('results'), fetch_redirect_response=False)
        p = TalentProfile.objects.get(user=self.user)
        self.assertTrue(p.opted_in)
        self.assertEqual(p.consent_version, CONSENT_VERSION)
        self.assertIsNotNone(p.opted_in_at)
        self.assertEqual(p.available_from, date(2026, 11, 1))
        self.assertIs(p.work_authorized, True)

    def test_unticking_when_in_pool_leaves_without_saving_answers(self):
        self.client.post(self.url, JOIN)
        data = dict(JOIN, job_type='contract'); data.pop('join')
        self.client.post(self.url, data)
        p = TalentProfile.objects.get(user=self.user)
        self.assertFalse(p.opted_in)
        self.assertIsNotNone(p.opted_out_at)
        self.assertEqual(p.job_type, 'full_time')

    def test_profile_toggle_leaves_pool_and_keeps_record(self):
        self.client.post(self.url, JOIN)
        r = self.client.post(reverse('talent_toggle'))
        self.assertRedirects(r, reverse('profile'))
        p = TalentProfile.objects.get(user=self.user)
        self.assertFalse(p.opted_in)
        self.assertIsNotNone(p.opted_out_at)

    def test_profile_toggle_when_out_goes_to_join_step(self):
        r = self.client.post(reverse('talent_toggle'))
        self.assertRedirects(r, self.url)

    def test_profile_page_shows_toggle(self):
        self.assertContains(self.client.get(reverse('profile')), 'Join the Talent Pool')


class ModelTests(TestCase):
    def test_opt_in_and_out_timestamps(self):
        p = TalentProfile(user=make_user())
        p.opt_in()
        self.assertEqual(p.consent_version, CONSENT_VERSION)
        self.assertIsNotNone(p.opted_in_at)
        self.assertIsNotNone(p.last_confirmed_at)
        p.opt_out()
        self.assertFalse(p.opted_in)
        self.assertIsNotNone(p.opted_out_at)


class IntroductionTests(TestCase):
    def setUp(self):
        self.talent = make_member('a@x.ca')
        self.role = EmployerRole.objects.create(company='Acme', title='Bookkeeper', city='Red Deer')
        self.intro = Introduction.objects.create(talent=self.talent, role=self.role)

    def url(self, answer='yes'):
        return reverse('talent_intro_respond', args=[self.intro.token, answer])

    def test_cannot_share_until_candidate_approves(self):
        self.assertFalse(self.intro.can_share())
        self.client.get(self.url())  # GET only shows the confirm page
        self.intro.refresh_from_db()
        self.assertEqual(self.intro.status, 'pending')
        self.client.post(self.url())
        self.intro.refresh_from_db()
        self.assertEqual(self.intro.status, 'approved')
        self.assertTrue(self.intro.can_share())

    def test_leaving_pool_revokes_sharing(self):
        self.client.post(self.url())
        self.talent.opt_out(); self.talent.save()
        self.intro.refresh_from_db()
        self.assertFalse(self.intro.can_share())

    def test_decline(self):
        self.client.post(self.url('no'))
        self.intro.refresh_from_db()
        self.assertEqual(self.intro.status, 'declined')
        self.assertFalse(self.intro.can_share())

    def test_reused_token_rejected(self):
        self.client.post(self.url('no'))
        r = self.client.post(self.url('yes'))
        self.assertTemplateUsed(r, 'talent/intro_closed.html')
        self.intro.refresh_from_db()
        self.assertEqual(self.intro.status, 'declined')

    def test_expired_token_rejected(self):
        Introduction.objects.filter(pk=self.intro.pk).update(
            requested_at=timezone.now() - timedelta(days=7, hours=1))
        r = self.client.post(self.url())
        self.assertTemplateUsed(r, 'talent/intro_closed.html')
        self.intro.refresh_from_db()
        self.assertEqual(self.intro.status, 'expired')

    def test_still_valid_just_under_seven_days(self):
        Introduction.objects.filter(pk=self.intro.pk).update(
            requested_at=timezone.now() - timedelta(days=6, hours=23))
        self.client.post(self.url())
        self.intro.refresh_from_db()
        self.assertEqual(self.intro.status, 'approved')

    def test_invalid_token_and_answer_404(self):
        self.assertEqual(self.client.get(reverse('talent_intro_respond', args=['nope', 'yes'])).status_code, 404)
        self.assertEqual(self.client.get(self.url('maybe')).status_code, 404)

    def test_opted_out_member_cannot_approve(self):
        self.talent.opt_out(); self.talent.save()
        r = self.client.post(self.url())
        self.assertTemplateUsed(r, 'talent/intro_closed.html')

    def test_admin_create_sends_request_email_without_company(self):
        admin = User.objects.create_superuser('admin', 'admin@x.ca', 'pw')
        self.client.force_login(admin)
        role = EmployerRole.objects.create(company='SecretCo', title='Office Manager', city='Airdrie')
        r = self.client.post(reverse('admin:talent_introduction_add'),
                             {'talent': self.talent.pk, 'role': role.pk, 'status': 'pending'})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        body = mail.outbox[0].body
        self.assertIn('Office Manager in Airdrie', body)
        self.assertNotIn('SecretCo', body)
        self.assertIn('Belvedere Pk SE', body)
        self.assertIn('Leave the Talent Pool', body)


class SharingTests(TestCase):
    def setUp(self):
        self.talent = make_member('s@x.ca')
        self.role = EmployerRole.objects.create(company='HiddenCo', title='Bookkeeper', city='Brooks')
        self.intro = Introduction.objects.create(talent=self.talent, role=self.role)
        self.admin = User.objects.create_superuser('admin', 'admin@x.ca', 'pw')

    def run_action(self):
        self.client.force_login(self.admin)
        return self.client.post(reverse('admin:talent_introduction_changelist'), {
            'action': 'mark_shared', '_selected_action': [self.intro.pk]}, follow=True)

    def test_mark_shared_only_after_member_approves(self):
        self.run_action()
        self.intro.refresh_from_db()
        self.assertEqual(self.intro.status, 'pending')
        Introduction.objects.filter(pk=self.intro.pk).update(status='approved')
        self.run_action()
        self.intro.refresh_from_db()
        self.assertEqual(self.intro.status, 'shared')
        self.assertIsNotNone(self.intro.shared_at)

    def test_cannot_mark_shared_after_member_leaves(self):
        Introduction.objects.filter(pk=self.intro.pk).update(status='approved')
        self.talent.opt_out(); self.talent.save()
        self.run_action()
        self.intro.refresh_from_db()
        self.assertEqual(self.intro.status, 'approved')

    def test_admin_cannot_set_status_by_hand(self):
        self.client.force_login(self.admin)
        url = reverse('admin:talent_introduction_change', args=[self.intro.pk])
        self.client.post(url, {'talent': self.talent.pk, 'role': self.role.pk, 'status': 'approved'})
        self.intro.refresh_from_db()
        self.assertEqual(self.intro.status, 'pending')

    def test_command_expires_unanswered_requests(self):
        old = Introduction.objects.create(
            talent=self.talent, role=EmployerRole.objects.create(company='C', title='Clerk'))
        Introduction.objects.filter(pk=old.pk).update(
            requested_at=timezone.now() - timedelta(days=8))
        call_command('talent_reconfirm', stdout=open('/dev/null', 'w'))
        old.refresh_from_db(); self.intro.refresh_from_db()
        self.assertEqual(old.status, 'expired')
        self.assertEqual(self.intro.status, 'pending')

    def test_profile_lists_introductions_without_company(self):
        self.client.force_login(self.talent.user)
        r = self.client.get(reverse('profile'))
        self.assertContains(r, 'Your introductions')
        self.assertContains(r, 'Bookkeeper in Brooks')
        self.assertContains(r, 'Waiting for your answer')
        self.assertContains(r, reverse('talent_intro_respond', args=[self.intro.token, 'yes']))
        self.assertNotContains(r, 'HiddenCo')

    def test_profile_hides_answer_links_once_answered(self):
        self.client.post(reverse('talent_intro_respond', args=[self.intro.token, 'no']))
        self.client.force_login(self.talent.user)
        r = self.client.get(reverse('profile'))
        self.assertContains(r, 'You said no')
        self.assertNotContains(r, reverse('talent_intro_respond', args=[self.intro.token, 'yes']))


class AdminExportTests(TestCase):
    def test_csv_excludes_opted_out(self):
        make_member('in@x.ca')
        out = make_member('out@x.ca'); out.opt_out(); out.save()
        admin = User.objects.create_superuser('admin', 'admin@x.ca', 'pw')
        self.client.force_login(admin)
        r = self.client.post(reverse('admin:talent_talentprofile_changelist'), {
            'action': 'export_csv',
            '_selected_action': list(TalentProfile.objects.values_list('pk', flat=True)),
        })
        csv = r.content.decode()
        self.assertIn('in@x.ca', csv)
        self.assertNotIn('out@x.ca', csv)


class ReconfirmTests(TestCase):
    def setUp(self):
        self.p = make_member('r@x.ca')
        TalentProfile.objects.filter(pk=self.p.pk).update(
            last_confirmed_at=timezone.now() - timedelta(days=91))
        self.p.refresh_from_db()

    def test_still_updates_last_confirmed(self):
        self.client.post(local_path(reconfirm_link(self.p, 'still')))
        self.p.refresh_from_db()
        self.assertFalse(self.p.is_stale())
        self.assertTrue(self.p.opted_in)

    def test_leave_opts_out(self):
        self.client.post(local_path(reconfirm_link(self.p, 'leave')))
        self.p.refresh_from_db()
        self.assertFalse(self.p.opted_in)

    def test_get_does_not_act(self):
        self.client.get(local_path(reconfirm_link(self.p, 'leave')))
        self.p.refresh_from_db()
        self.assertTrue(self.p.opted_in)

    def test_bad_token_rejected(self):
        r = self.client.post(reverse('talent_reconfirm', args=['bad', 'leave']))
        self.assertTemplateUsed(r, 'talent/intro_closed.html')

    def test_command_emails_stale_members_once_per_cycle(self):
        make_member('fresh@x.ca')
        call_command('talent_reconfirm', stdout=open('/dev/null', 'w'))
        self.assertEqual([m.to for m in mail.outbox], [['r@x.ca']])
        call_command('talent_reconfirm', stdout=open('/dev/null', 'w'))
        self.assertEqual(len(mail.outbox), 1)  # a daily run doesn't repeat


class MatchingTests(TestCase):
    def setUp(self):
        JobTitle.objects.create(
            id='financial_analyst', sector='finance', title='Financial / Accounting Analyst', tier=2,
            core_skills=['Financial reporting', 'IFRS standards'], supporting_skills=[])
        self.role = EmployerRole.objects.create(company='Acme', title='Accounting Technician',
                                                city='Grande Prairie')

    def test_needs_two_matches(self):
        make_member('one@x.ca')
        self.assertEqual(candidates_for(self.role), [])
        make_member('two@x.ca')
        self.assertEqual(len(candidates_for(self.role)), 2)

    def test_excludes_opted_out_stale_unauthorized_and_out_of_province(self):
        make_member('a@x.ca'); make_member('b@x.ca')
        out = make_member('out@x.ca'); out.opt_out(); out.save()
        stale = make_member('stale@x.ca')
        TalentProfile.objects.filter(pk=stale.pk).update(last_confirmed_at=timezone.now() - timedelta(days=91))
        unauth = make_member('unauth@x.ca'); unauth.work_authorized = False; unauth.save()
        make_member('on@x.ca', province='ON', relocation='no')
        make_member('reloc@x.ca', province='ON', relocation='yes')
        emails = sorted(p.user.email for p in candidates_for(self.role))
        self.assertEqual(emails, ['a@x.ca', 'b@x.ca', 'reloc@x.ca'])

    def test_nigerian_title_fits_canadian_role(self):
        role = EmployerRole.objects.create(company='Acme', title='Account Manager', city='Calgary')
        for email in ('ro1@x.ca', 'ro2@x.ca'):
            p = make_member(email, title='Relationship Officer')
            SkillProfile.objects.filter(user=p.user).update(extracted_skills=['Cooking'])
        self.assertEqual(len(candidates_for(role)), 2)


class LaunchHardeningTests(TestCase):
    def setUp(self):
        self.talent = make_member('h@x.ca')
        self.role = EmployerRole.objects.create(company='Acme', title='Bookkeeper', city='Red Deer')
        self.intro = Introduction.objects.create(talent=self.talent, role=self.role)

    def test_answer_rejected_if_expiry_job_ran_first(self):
        url = reverse('talent_intro_respond', args=[self.intro.token, 'yes'])
        # The page was opened while pending; the request expires before the click lands
        Introduction.objects.filter(pk=self.intro.pk).update(status='expired')
        self.client.post(url)
        self.intro.refresh_from_db()
        self.assertEqual(self.intro.status, 'expired')

    def test_mark_shared_rechecks_member_left_after_page_loaded(self):
        Introduction.objects.filter(pk=self.intro.pk).update(status='approved')
        self.intro.refresh_from_db()
        stale_copy = Introduction.objects.select_related('talent').get(pk=self.intro.pk)
        self.talent.opt_out(); self.talent.save()
        self.assertTrue(stale_copy.can_share())  # in-memory copy still says opted in
        self.assertFalse(stale_copy.mark_shared())
        self.intro.refresh_from_db()
        self.assertEqual(self.intro.status, 'approved')

    def test_leave_link_works_after_reconfirm_window(self):
        from unittest.mock import patch
        link = local_path(reconfirm_link(self.talent, 'leave'))
        still = local_path(reconfirm_link(self.talent, 'still'))
        later = timezone.now() + timedelta(days=75)
        with patch('django.core.signing.time.time', return_value=later.timestamp()):
            self.client.post(still)
            self.talent.refresh_from_db()
            self.assertTrue(self.talent.opted_in)
            self.client.post(link)
        self.talent.refresh_from_db()
        self.assertFalse(self.talent.opted_in)

    def test_csv_excludes_stale_consent(self):
        stale = make_member('stale@x.ca')
        TalentProfile.objects.filter(pk=stale.pk).update(
            last_confirmed_at=timezone.now() - timedelta(days=91))
        admin = User.objects.create_superuser('admin', 'admin@x.ca', 'pw')
        self.client.force_login(admin)
        r = self.client.post(reverse('admin:talent_talentprofile_changelist'), {
            'action': 'export_csv',
            '_selected_action': list(TalentProfile.objects.values_list('pk', flat=True)),
        })
        csv = r.content.decode()
        self.assertIn('h@x.ca', csv)
        self.assertNotIn('stale@x.ca', csv)
