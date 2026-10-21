"""Turning matcher results into the rows a GapReport stores."""
from django.utils import timezone

from .matching import MATCHER_VERSION, get_results_for_user


def report_rows(results):
    return [{
        'job_id': r['job'].id,
        'job_title': r['job'].title,
        'sector': r['job'].sector,
        'tier': r['job'].tier,
        'score': r['score'],
        'band': r['band'],
        'core_matched': r['core_matched'],
        'core_missing': r['core_missing'],
        'supporting_matched': r['supporting_matched'],
        'supporting_missing': r['supporting_missing'],
        'total_core': r['total_core'],
        'matched_from': [[req, mine] for req, mine in r['matched_from'].items()],
        'cert_missing': r['cert_missing'],
        'cert_capped': r['cert_capped'],
        'cert_cap': r['cert_cap'],
        'terminology_note': r['terminology_note'],
        'special_warning': r['special_warning'],
        'recommended_actions': r['job'].recommended_actions,
        'missing_certifications': r['missing_certifications'],
        'certs_held': r['certs_held'],
        'target_bump': bool(r.get('target_bump')),
        'credential_bump': bool(r.get('credential_bump')),
        'title_equivalent': bool(r.get('title_equivalent')),
    } for r in results]


def match_skill_profile(sp, sectors):
    return report_rows(get_results_for_user(
        sp.extracted_skills, sectors, target_title=sp.target_title,
        highest_credential=sp.highest_credential, current_title=sp.current_title,
    ))


def rescore(report):
    """Re-run a saved report under the current matcher. Keeps each job's old score
    as previous_score so the member can see what moved. Returns True if anything changed."""
    sectors = getattr(getattr(report.user, 'profile', None), 'target_sectors', None) or []
    old = {r['job_id']: r['score'] for r in report.results}
    rows = match_skill_profile(report.skill_profile, sectors)
    for row in rows:
        row['previous_score'] = old.get(row['job_id'])
    changed = ([(r['job_id'], r['score']) for r in rows]
               != [(r['job_id'], r['score']) for r in report.results])
    report.results = rows
    report.matcher_version = MATCHER_VERSION
    if changed:
        report.rescored_at = timezone.now()
    report.save(update_fields=['results', 'matcher_version', 'rescored_at'])
    return changed
