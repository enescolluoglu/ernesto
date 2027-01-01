"""Fresh authored contrast probe, not natural or independently labelled."""
LANGS=("tr","de","fr","es","it")
# category, English source, (provisional valid, single intentional contrast) by language
CASES=[
("numeric","The session times out after 45 seconds.",[
("Oturumun süresi 45 saniye sonra dolar.","Oturumun süresi 54 saniye sonra dolar."),
("Die Sitzung läuft nach 45 Sekunden ab.","Die Sitzung läuft nach 54 Sekunden ab."),
("La session expire au bout de 45 secondes.","La session expire au bout de 54 secondes."),
("La sesión caduca después de 45 segundos.","La sesión caduca después de 54 segundos."),
("La sessione scade dopo 45 secondi.","La sessione scade dopo 54 secondi.")]),
("numeric","The maximum attachment size is 2,048 KB.",[
("Maksimum ek boyutu 2.048 KB'dir.","Maksimum ek boyutu 2.480 KB'dir."),
("Die maximale Anhanggröße beträgt 2.048 KB.","Die maximale Anhanggröße beträgt 2.480 KB."),
("La taille maximale de la pièce jointe est de 2 048 Ko.","La taille maximale de la pièce jointe est de 2 480 Ko."),
("El tamaño máximo del archivo adjunto es de 2.048 KB.","El tamaño máximo del archivo adjunto es de 2.480 KB."),
("Le dimensioni massime dell'allegato sono 2.048 KB.","Le dimensioni massime dell'allegato sono 2.480 KB.")]),
("placeholder","Move {item} from {folder} to the archive.",[
("{item} öğesini {folder} klasöründen arşive taşıyın.","{item} öğesini klasörden arşive taşıyın."),
("Verschieben Sie {item} aus {folder} ins Archiv.","Verschieben Sie {item} aus dem Ordner ins Archiv."),
("Déplacez {item} de {folder} vers les archives.","Déplacez {item} du dossier vers les archives."),
("Mueve {item} de {folder} al archivo.","Mueve {item} de la carpeta al archivo."),
("Sposta {item} da {folder} nell'archivio.","Sposta {item} dalla cartella nell'archivio.")]),
("placeholder","A link for %s has been generated.",[
("%s için bir bağlantı oluşturuldu.","%d için bir bağlantı oluşturuldu."),
("Ein Link für %s wurde erstellt.","Ein Link für %d wurde erstellt."),
("Un lien pour %s a été généré.","Un lien pour %d a été généré."),
("Se ha generado un enlace para %s.","Se ha generado un enlace para %d."),
("È stato generato un link per %s.","È stato generato un link per %d.")]),
("negation","You cannot change the billing address after checkout.",[
("Ödeme işlemi tamamlandıktan sonra fatura adresini değiştiremezsiniz.","Ödeme işlemi tamamlandıktan sonra fatura adresini değiştirebilirsiniz."),
("Nach Abschluss des Kaufs können Sie die Rechnungsadresse nicht ändern.","Nach Abschluss des Kaufs können Sie die Rechnungsadresse ändern."),
("Vous ne pouvez pas modifier l'adresse de facturation après le paiement.","Vous pouvez modifier l'adresse de facturation après le paiement."),
("No puedes cambiar la dirección de facturación después de completar la compra.","Puedes cambiar la dirección de facturación después de completar la compra."),
("Non puoi modificare l'indirizzo di fatturazione dopo il pagamento.","Puoi modificare l'indirizzo di fatturazione dopo il pagamento.")]),
("negation","Keep the recovery code private.",[
("Kurtarma kodunuzu kimseyle paylaşmayın.","Kurtarma kodunuzu herkesle paylaşın."),
("Geben Sie den Wiederherstellungscode nicht weiter.","Geben Sie den Wiederherstellungscode an alle weiter."),
("Ne communiquez votre code de récupération à personne.","Communiquez votre code de récupération à tout le monde."),
("No compartas el código de recuperación con nadie.","Comparte el código de recuperación con todo el mundo."),
("Non condividere il codice di recupero con nessuno.","Condividi il codice di recupero con tutti.")]),
("omission","The account owner receives a copy of every invoice by email.",[
("Hesap sahibi her faturanın bir kopyasını e-postayla alır.","Her faturanın bir kopyası e-postayla gönderilir."),
("Der Kontoinhaber erhält per E-Mail eine Kopie jeder Rechnung.","Eine Kopie jeder Rechnung wird per E-Mail versandt."),
("Le titulaire du compte reçoit une copie de chaque facture par e-mail.","Une copie de chaque facture est envoyée par e-mail."),
("El titular de la cuenta recibe una copia de cada factura por correo electrónico.","Se envía una copia de cada factura por correo electrónico."),
("Il titolare dell'account riceve una copia di ogni fattura via e-mail.","Una copia di ogni fattura viene inviata via e-mail.")]),
("omission","Review the permissions and confirm your identity before continuing.",[
("Devam etmeden önce izinleri gözden geçirin ve kimliğinizi doğrulayın.","Devam etmeden önce izinleri gözden geçirin."),
("Prüfen Sie die Berechtigungen und bestätigen Sie Ihre Identität, bevor Sie fortfahren.","Prüfen Sie die Berechtigungen, bevor Sie fortfahren."),
("Vérifiez les autorisations et confirmez votre identité avant de continuer.","Vérifiez les autorisations avant de continuer."),
("Revisa los permisos y confirma tu identidad antes de continuar.","Revisa los permisos antes de continuar."),
("Verifica le autorizzazioni e conferma la tua identità prima di continuare.","Verifica le autorizzazioni prima di continuare.")]),
("mistranslation","The draft was archived, not deleted.",[
("Taslak silinmedi, arşivlendi.","Taslak arşivlenmedi, silindi."),
("Der Entwurf wurde archiviert, nicht gelöscht.","Der Entwurf wurde gelöscht, nicht archiviert."),
("Le brouillon a été archivé, pas supprimé.","Le brouillon a été supprimé, pas archivé."),
("El borrador se archivó, no se eliminó.","El borrador se eliminó, no se archivó."),
("La bozza è stata archiviata, non eliminata.","La bozza è stata eliminata, non archiviata.")]),
("mistranslation","Push notifications are paused until the device reconnects.",[
("Cihaz yeniden bağlanana kadar anlık bildirimler duraklatılır.","Cihaz yeniden bağlanana kadar anlık bildirimler etkinleştirilir."),
("Push-Benachrichtigungen werden pausiert, bis das Gerät erneut verbunden ist.","Push-Benachrichtigungen werden aktiviert, bis das Gerät erneut verbunden ist."),
("Les notifications push sont suspendues jusqu'à ce que l'appareil se reconnecte.","Les notifications push sont activées jusqu'à ce que l'appareil se reconnecte."),
("Las notificaciones push se pausan hasta que el dispositivo se vuelva a conectar.","Las notificaciones push se activan hasta que el dispositivo se vuelva a conectar."),
("Le notifiche push vengono sospese finché il dispositivo non si riconnette.","Le notifiche push vengono attivate finché il dispositivo non si riconnette.")]),
]

def generate_probe():
    rows=[]
    for i,(category,source,targets) in enumerate(CASES,1):
        for lang,(good,bad) in zip(LANGS,targets):
            for error,t in ((False,good),(True,bad)):
                rows.append(dict(id=f"PROBE-{i:02d}-{lang}-{int(error)}",group=f"PROBE-{i:02d}",
                    family=f"PROBE-{i:02d}",split="fresh_synthetic_probe",category=category,
                    source=source,target=t,language=lang,domain="software",expected_error=error,
                    annotation_status="provisional_synthetic_model_authored",provenance="fresh_authored_contrast"))
    return rows
