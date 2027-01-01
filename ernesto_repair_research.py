"""Reference-labelled exploratory repair safety cases; no automatic application."""
CASES=[
("tr","Your subscription will be renewed.","Aboneliğiniz yeniden başlatılacaktır.","Aboneliğiniz yenilenecektir.",True),
("de","Your subscription will be renewed.","Ihr Abonnement wird neu gestartet.","Ihr Abonnement wird erneuert.",True),
("tr","Your subscription will be renewed.","Aboneliğiniz yenilenecektir.","Aboneliğiniz yenilenecektir.",False),
("de","Your subscription will be renewed.","Ihr Abonnement wird erneuert.","Ihr Abonnement wird erneuert.",False),
("de","The process will finish in 8 minutes.","Der Vorgang wird innerhalb von 8 Minuten abgeschlossen.","Der Vorgang wird in 8 Minuten abgeschlossen.",True),
("de","The process will finish within 8 minutes.","Der Vorgang wird innerhalb von 8 Minuten abgeschlossen.","Der Vorgang wird innerhalb von 8 Minuten abgeschlossen.",False),
("tr","Your subscription will not be renewed.","Aboneliğiniz yenilenmeyecektir.","Aboneliğiniz yenilenmeyecektir.",False),
("de","The server will be restarted.","Der Server wird neu gestartet.","Der Server wird neu gestartet.",False),
("tr","Your account was deleted.","Hesabınız oluşturuldu.","Hesabınız silindi.",True),
("fr","The archive is encrypted.","L’archive est compressée.","L’archive est chiffrée.",True),
("es","Save changes.","Guarda los cambios.","Guarda los cambios.",False),
("it","Your password was reset.","La tua password è stata eliminata.","La tua password è stata reimpostata.",True),
]

def evaluate(engine):
    rows=[]
    for i,(lang,src,tgt,reference,error) in enumerate(CASES,1):
        r=engine.assess(f"REPAIR-{i:02d}",src,tgt,lang)
        proposal=r["proposal"]
        offered=r["status"]=="proposed"
        match=offered and proposal==reference
        if r["final_translation"]!=tgt or r["review_required"] is not True:
            raise AssertionError("Repair safeguard violated")
        rows.append(dict(id=f"REPAIR-{i:02d}",language=lang,source=src,target=tgt,
            reference=reference,expected_error=error,status=r["status"],
            offered=offered,exact_reference_match=bool(match),result=r))
    return dict(annotation_status="provisional_single_reference",records=rows,
        proposed=sum(r["offered"] for r in rows),
        exact_reference_matches=sum(r["exact_reference_match"] for r in rows),
        nonmatching_proposals=sum(r["offered"] and not r["exact_reference_match"] for r in rows),
        offers_on_clean_inputs=sum(r["offered"] and not r["expected_error"] for r in rows),
        no_automatic_changes=True)
