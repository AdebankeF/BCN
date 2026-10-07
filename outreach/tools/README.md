# Lead harvesting tools

`harvest.py` reads Alberta Chamber of Commerce member directories (GrowthZone platform), opens each member's own website, and keeps members whose site loads and publishes an email. It skips staffing agencies (competitors), political and religious groups, individual memberships and national brands.

`merge.py` adds the results to `outreach/alberta_leads.csv`, skipping anything already there (same email, website domain or name), plus role addresses (privacy@, noreply@ ...) and national chains.

```bash
mkdir -p /tmp/harvest_out
python3 -I outreach/tools/harvest.py /tmp/harvest_out \
  https://business.airdriechamber.ab.ca/list https://business.cochranechamber.ca/list \
  https://business.reddeerchamber.com/list https://business.lloydminsterchamber.com/list \
  https://business.fortmcmurraychamber.ca/list https://business.stalbertchamber.com/list \
  https://business.fortsaskchamber.com/list \
  https://business.lethbridgechamber.com/member-directory \
  https://business.grandeprairiechamber.com/member-directory \
  https://business.southeastalbertachamber.ca/member-directory
python3 -I outreach/tools/merge.py /tmp/harvest_out/leads.csv outreach/alberta_leads.csv
```

Run on 2026-10-07: 6,537 members, 4,517 working websites, 3,011 with a public email, 2,691 new after de-duplication and filters. Takes about 20 minutes.
