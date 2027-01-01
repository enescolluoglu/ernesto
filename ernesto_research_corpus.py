"""Synthetic contrast suite: ten template families, 500 provisional cases."""
LANGS=("tr","de","fr","es","it")
# family, split, error type, source, value list, (good, mutated) per language
FAMILIES=[
("upload_limit","calibration","numeric","The upload limit is <<v>> MB.",["12","24","36","48"],[
("Yükleme sınırı <<v>> MB'dir.","Yükleme sınırı 99 MB'dir."),
("Das Upload-Limit beträgt <<v>> MB.","Das Upload-Limit beträgt 99 MB."),
("La limite de téléversement est de <<v>> Mo.","La limite de téléversement est de 99 Mo."),
("El límite de carga es de <<v>> MB.","El límite de carga es de 99 MB."),
("Il limite di caricamento è di <<v>> MB.","Il limite di caricamento è di 99 MB.")]),
("backup_retention","challenge","numeric","Backups are retained for <<v>> hours.",["3","6","9","18","30","72"],[
("Yedekler <<v>> saat saklanır.","Yedekler 2 saat saklanır."),
("Sicherungen werden <<v>> Stunden aufbewahrt.","Sicherungen werden 2 Stunden aufbewahrt."),
("Les sauvegardes sont conservées pendant <<v>> heures.","Les sauvegardes sont conservées pendant 2 heures."),
("Las copias de seguridad se conservan durante <<v>> horas.","Las copias de seguridad se conservan durante 2 horas."),
("Le copie di backup vengono conservate per <<v>> ore.","Le copie di backup vengono conservate per 2 ore.")]),
("invite_placeholder","calibration","placeholder","Invite <<v>> to the workspace.",["{owner}","{member}","{contact}","{guest}"],[
("<<v>> kişisini çalışma alanına davet edin.","Kişiyi çalışma alanına davet edin."),
("Laden Sie <<v>> in den Arbeitsbereich ein.","Laden Sie die Person in den Arbeitsbereich ein."),
("Invitez <<v>> dans l’espace de travail.","Invitez la personne dans l’espace de travail."),
("Invita a <<v>> al espacio de trabajo.","Invita a la persona al espacio de trabajo."),
("Invita <<v>> nell’area di lavoro.","Invita la persona nell’area di lavoro.")]),
("sync_placeholder","challenge","placeholder","The file <<v>> is ready to sync.",["{filename}","{path}","{document}","{item}","{asset}","{record}"],[
("<<v>> dosyası eşitlenmeye hazır.","Dosya eşitlenmeye hazır."),
("Die Datei <<v>> kann synchronisiert werden.","Die Datei kann synchronisiert werden."),
("Le fichier <<v>> est prêt à être synchronisé.","Le fichier est prêt à être synchronisé."),
("El archivo <<v>> está listo para sincronizarse.","El archivo está listo para sincronizarse."),
("Il file <<v>> è pronto per la sincronizzazione.","Il file è pronto per la sincronizzazione.")]),
("silent_notification","calibration","negation","No notifications will be sent for <<v>> days.",["2","4","7","14"],[
("<<v>> gün boyunca bildirim gönderilmeyecek.","<<v>> gün boyunca bildirim gönderilecek."),
("<<v>> Tage lang werden keine Benachrichtigungen gesendet.","<<v>> Tage lang werden Benachrichtigungen gesendet."),
("Aucune notification ne sera envoyée pendant <<v>> jours.","Des notifications seront envoyées pendant <<v>> jours."),
("No se enviarán notificaciones durante <<v>> días.","Se enviarán notificaciones durante <<v>> días."),
("Per <<v>> giorni non verranno inviate notifiche.","Per <<v>> giorni verranno inviate notifiche.")]),
("disable_export","challenge","negation","You cannot export more than <<v>> files at once.",["3","5","8","16","32","64"],[
("Tek seferde <<v>> dosyadan fazlasını dışa aktaramazsınız.","Tek seferde <<v>> dosyadan fazlasını dışa aktarabilirsiniz."),
("Sie können nicht mehr als <<v>> Dateien gleichzeitig exportieren.","Sie können mehr als <<v>> Dateien gleichzeitig exportieren."),
("Vous ne pouvez pas exporter plus de <<v>> fichiers à la fois.","Vous pouvez exporter plus de <<v>> fichiers à la fois."),
("No puedes exportar más de <<v>> archivos a la vez.","Puedes exportar más de <<v>> archivos a la vez."),
("Non puoi esportare più di <<v>> file contemporaneamente.","Puoi esportare più di <<v>> file contemporaneamente.")]),
("restore_omission","calibration","omission","<<v>> restored your files and preserved their permissions.",["Orbia","Velora","Nuvexa","Taviro"],[
("<<v>> dosyalarınızı geri yükledi ve izinlerini korudu.","<<v>> dosyalarınızı geri yükledi."),
("<<v>> hat Ihre Dateien wiederhergestellt und ihre Berechtigungen beibehalten.","<<v>> hat Ihre Dateien wiederhergestellt."),
("<<v>> a restauré vos fichiers et conservé leurs autorisations.","<<v>> a restauré vos fichiers."),
("<<v>> restauró tus archivos y conservó sus permisos.","<<v>> restauró tus archivos."),
("<<v>> ha ripristinato i tuoi file e mantenuto le relative autorizzazioni.","<<v>> ha ripristinato i tuoi file.")]),
("sharing_omission","challenge","omission","Before sharing a report, <<v>> removes personal information and saves an audit log.",["Avelis","Corvexa","Doreli","Iveron","Lunavo","Zevora"],[
("<<v>> raporu paylaşmadan önce kişisel bilgileri kaldırır ve bir denetim günlüğü kaydeder.","<<v>> raporu paylaşmadan önce bir denetim günlüğü kaydeder."),
("Vor der Freigabe eines Berichts entfernt <<v>> personenbezogene Daten und speichert ein Prüfprotokoll.","Vor der Freigabe eines Berichts speichert <<v>> ein Prüfprotokoll."),
("Avant de partager un rapport, <<v>> supprime les données personnelles et enregistre un journal d’audit.","Avant de partager un rapport, <<v>> enregistre un journal d’audit."),
("Antes de compartir un informe, <<v>> elimina los datos personales y guarda un registro de auditoría.","Antes de compartir un informe, <<v>> guarda un registro de auditoría."),
("Prima di condividere un rapporto, <<v>> rimuove i dati personali e salva un registro di controllo.","Prima di condividere un rapporto, <<v>> salva un registro di controllo.")]),
("encryption","calibration","mistranslation","<<v>> encrypts the archive before uploading it.",["Pelora","Sorevi","Meravo","Teruna"],[
("<<v>> arşivi yüklemeden önce şifreler.","<<v>> arşivi yüklemeden önce sıkıştırır."),
("<<v>> verschlüsselt das Archiv vor dem Hochladen.","<<v>> komprimiert das Archiv vor dem Hochladen."),
("<<v>> chiffre l’archive avant de la téléverser.","<<v>> compresse l’archive avant de la téléverser."),
("<<v>> cifra el archivo antes de subirlo.","<<v>> comprime el archivo antes de subirlo."),
("<<v>> cifra l’archivio prima di caricarlo.","<<v>> comprime l’archivio prima di caricarlo.")]),
("save_delete","challenge","mistranslation","<<v>> saved the draft locally.",["Arveno","Boreli","Civara","Evaron","Fureli","Garavo"],[
("<<v>> taslağı yerel olarak kaydetti.","<<v>> taslağı yerel olarak sildi."),
("<<v>> hat den Entwurf lokal gespeichert.","<<v>> hat den Entwurf lokal gelöscht."),
("<<v>> a enregistré le brouillon localement.","<<v>> a supprimé le brouillon localement."),
("<<v>> guardó el borrador localmente.","<<v>> eliminó el borrador localmente."),
("<<v>> ha salvato la bozza in locale.","<<v>> ha eliminato la bozza in locale.")]),
]

def generate():
    rows=[]
    for name,split,category,source,values,translations in FAMILIES:
        if not (len(translations) == len(LANGS)):
            raise AssertionError('Validation failed: ernesto_research_corpus.py:70')
        for i,value in enumerate(values,1):
            for lang,(good,bad) in zip(LANGS,translations):
                for error,template in [(False,good),(True,bad)]:
                    rows.append(dict(id=f"{name}-{i}-{lang}-{int(error)}",
                        group=f"{name}-{i}",family=name,split=split,category=category,
                        source=source.replace("<<v>>",value),
                        target=template.replace("<<v>>",value),language=lang,
                        expected_error=error,domain="software",
                        annotation_status="provisional_synthetic_model_authored",
                        provenance="original_template_contrast"))
    if not (len(rows) == 500):
        raise AssertionError('Validation failed: ernesto_research_corpus.py:81')
    if not (len({r['id'] for r in rows}) == 500):
        raise AssertionError('Validation failed: ernesto_research_corpus.py:82')
    return rows
