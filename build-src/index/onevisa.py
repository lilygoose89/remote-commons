# ---- One visa per country (code review P1-3; Lily, 13 Dec 2026: never use more than one visa per country) ----
# Thailand has two programmes in my Nomad Visa Database: the Destination Thailand Visa (DTV), chosen for Stay because it is
# the visa built for remote workers, and the LTR Visa (Work-from-Thailand Professional). Every Thailand Stay and Settle field
# below comes from the DTV or from Thailand's general tax rule, never from the LTR. A field the DTV sources do not document is
# left out, so it shows as missing.
_load_1v=load
def load():
    C,MOD,M,codes,raw=_load_1v()
    th=raw.get('TH')
    if th is not None:
        DTV='Destination Thailand Visa (DTV) \u2014 workcation / remote-work category'
        MFA='https://image.mfa.go.th/mfa/0/xJ3BrCz2xe/DTV_Infographic.pdf'
        STAY=('%s: 180 days per entry, plus one extension of stay of not more than 180 days per entry, so 12 months in total with that extension. '
              'After 180 + 180 days the holder must depart and may re-enter on the same DTV within the 5-year visa validity. '
              'From my Nomad Visa Database, read on the official Ministry of Foreign Affairs DTV infographic.')%DTV
        for k in ('stay_visa','stay_months'):
            if k in th:
                x=dict(th[k]); x.update(val=12,src=MFA,checked='2026-12-12')
                if k=='stay_visa':
                    x.update(num=1.0,norm=1.0,show='Yes, up to 12 Months',note=STAY+' Shown, not scored: whether a remote work visa exists and how long it allows in total, including renewals. Yes, 12 months or more.')
                else:
                    x.update(num=12.0,norm=None,show='12 Months',note='Longest total stay on the remote work visa, including renewals. Shown, not scored. '+STAY)
                th[k]=x
        th.pop('visa_income',None)  # DTV: no official minimum income found; the 500,000 THB is a funds balance, not an income threshold
        # Tax on foreign income: the LTR exemption does not apply to the DTV. Use Thailand's general rule from the Revenue Department.
        th['tax_cat']=dict(num=0.7,norm=0.7,val='Remittance Basis',show='Remittance Basis',
            note=('Thailand taxes residents on foreign income only when it is brought into the country. The page says: \u201cFurthermore, as a tax resident earning assessable income from outside Thailand, '
                  'you will only be subject to tax if such income is earned in any tax year starting from January 1, 2024 onwards and is remitted to Thailand, either fully or partially, in the same or a later tax year.\u201d '
                  'Category scores (my tax scale): no income tax 100, exempt under a remote work visa 90, remittance or territorial 70, special regime 60, taxed if resident 20.'),
            src='https://www.rd.go.th/fileadmin/download/english_form/2024/GUIDE_90_67_Complete.pdf',ok=True,checked='2026-12-12')
        th.pop('set_tax',None)  # DTV pages: local work and tax not stated clearly (my Nomad Visa Database, checked 12 Dec 2026)
        bad=[k for k in ('stay_visa','stay_months','visa_fee','visa_income','visa_wp','tax_cat','set_renew','set_family','set_pr','set_tax','settle_step') if k in th and 'LTR' in (th[k].get('note') or '')]
        if bad: raise SystemExit('One-visa check failed for Thailand: LTR still named in %s'%bad)
    return C,MOD,M,codes,raw
