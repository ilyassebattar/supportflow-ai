"""Corpus fictif en français. Une ligne par observation, ensembles disjoints."""

CATS = ["Technique", "Facturation", "Livraison", "Compte", "Autre"]
TRAIN = [
    """Erreur 500 sur la page
Le serveur ne répond plus
L'application plante à chaque démarrage
Incident technique sur le site
Bug de chargement du tableau de bord
Panne générale du service
L'export CSV ne fonctionne plus
Écran blanc sur mobile
Le site est lent et se bloque
Problème de synchronisation API
Connexion au serveur impossible
Erreur de mise à jour logiciel
Impossible de télécharger le fichier
Application indisponible""",
    """Facture du mois manquante
Le paiement a été refusé
Double prélèvement bancaire
Contester le montant débité
Besoin d'une copie de ma facture
Remboursement de ma commande
Ma carte est débitée deux fois
Modifier l'adresse de facturation
Erreur de TVA sur la facture
Paiement par carte en échec
Reçu de paiement introuvable
Demande de remboursement
Prélèvement en double
Tarif incorrect sur mon abonnement""",
    """Colis non reçu
Suivre mon colis
Ma commande est en retard
Modifier l'adresse de livraison
Quand vais-je recevoir le colis
Livraison en retard
Problème avec le transporteur
Numéro de suivi de commande
Le livreur ne passe pas
Colis endommagé à la réception
Commande pas encore expédiée
Retard d'expédition
Changer de point relais
Date de livraison prévue""",
    """Réinitialiser le mot de passe
Connexion impossible à mon compte
Changer mon adresse e-mail
Compte bloqué
Code de vérification non reçu
Je ne peux plus me connecter
Supprimer mon profil
Accès à mon espace personnel
Identifiants oubliés
Mot de passe oublié
Modification de mon profil
Lien de réinitialisation expiré
Déverrouiller mon compte
Double authentification""",
    """Question sur vos horaires
Proposition de partenariat
Demande de renseignements
Comment contacter votre équipe
Avez-vous des offres pour étudiants
Merci pour votre aide
Je propose une idée
Demande de stage
Suggestions d'amélioration
Recrutement et candidature
Informations générales
Demande de démonstration
Vos coordonnées
Où se trouvent vos bureaux""",
]
VAL = [
    "Panne du serveur web",
    "Erreur de facturation",
    "Où est ma commande",
    "Mon compte est verrouillé",
    "Votre équipe recrute-t-elle",
]
TEST = [
    [
        "Une erreur 503 apparaît",
        "L’application se ferme au lancement",
        "Le site web ne répond pas",
        "Export impossible en CSV",
        "La mise à jour plante",
        "Les écrans de mon ordinateur restent noirs",
    ],
    [
        "Je ne retrouve pas ma facture de juin",
        "Le paiement est rejeté par la banque",
        "Vous avez débité ma carte deux fois",
        "Je souhaite un remboursement rapide",
        "Montant injustifié sur le reçu",
        "Est-ce possible de régler en espèces",
    ],
    [
        "Le colis est arrivé cassé",
        "Le suivi de mon envoi ne bouge plus",
        "Le transporteur a perdu mon paquet",
        "Ma commande aurait dû arriver hier",
        "Corriger une adresse de livraison",
        "Quand aura lieu la prochaine expédition",
    ],
    [
        "Accès à mon compte refusé",
        "Comment modifier mon mot de passe",
        "J’ai perdu mes identifiants",
        "Je ne reçois pas le code de connexion",
        "Je veux fermer mon profil",
        "Mon adresse mail a changé",
    ],
    [
        "Quels sont les horaires le dimanche",
        "Je cherche un stage chez vous",
        "Je voudrais voir une démonstration",
        "Peut-on devenir partenaire",
        "Où êtes vous situés",
        "Un grand merci à toute l’équipe",
    ],
]
FAQ = [
    (
        "Réinitialiser son mot de passe",
        "Sur l’écran de connexion, choisissez « Mot de passe oublié ». Indiquez votre adresse e-mail puis ouvrez le lien reçu. Le lien reste valide 20 minutes. Vérifiez les courriers indésirables avant de renouveler la demande.",
    ),
    (
        "Retrouver une facture",
        "Dans votre espace boutique, ouvrez « Facturation », puis « Mes factures ». Sélectionnez le mois souhaité et cliquez sur « Télécharger le PDF ». Si la facture manque, précisez le mois au support.",
    ),
    (
        "Suivre la livraison d’une commande",
        "Dans « Mes commandes », sélectionnez la commande puis « Suivre le colis ». Le suivi peut prendre 24 heures pour apparaître après l’expédition. Au-delà, communiquez la référence de commande au support.",
    ),
    (
        "Paiement par carte refusé",
        "Vérifiez la date de validité de la carte et le plafond de paiement auprès de votre banque. Si le refus persiste, indiquez au support l’heure de la tentative, sans transmettre de données bancaires.",
    ),
    (
        "Erreur 500 ou écran blanc",
        "Rechargez la page puis réessayez dans une fenêtre de navigation privée. Si le problème persiste, indiquez la page concernée, le navigateur et l’heure de l’erreur. Masquez toute information personnelle sur les captures.",
    ),
    (
        "Modifier son adresse e-mail",
        "Ouvrez « Mon compte », puis « Profil » dans la boutique. Saisissez la nouvelle adresse et confirmez le changement depuis le message de vérification.",
    ),
    (
        "Horaires du service client",
        "Notre équipe répond du lundi au vendredi de 9 h à 18 h, heure de Casablanca. Le portail accepte les demandes 24 h sur 24.",
    ),
    (
        "Double prélèvement ou remboursement",
        "Relevez la référence de commande, la date et le montant du paiement. Un agent doit vérifier le dossier avant toute décision. Ne communiquez jamais le numéro complet de votre carte.",
    ),
    (
        "Code de vérification non reçu",
        "Vérifiez le dossier des courriers indésirables et l’adresse affichée. Attendez deux minutes avant de demander un nouveau code. Ne partagez jamais ce code.",
    ),
    (
        "Exporter un tableau en CSV",
        "Dans la boutique, ouvrez le tableau souhaité et choisissez « Exporter », puis « CSV ». Si le téléchargement échoue, vérifiez que votre navigateur autorise les téléchargements.",
    ),
    (
        "Incident majeur et escalade",
        "Vérifier le tableau des incidents, prévenir le superviseur de permanence et regrouper les signalements liés à la panne. Ne communiquer aucun délai non confirmé.",
    ),
]
CASES = [
    ("Comment récupérer ma facture ?", 1),
    ("Où se trouve le colis de ma commande ?", 2),
    ("Mon mot de passe est perdu", 0),
    ("Quels sont vos horaires ?", 6),
    ("Ma carte est refusée au paiement", 3),
    ("J’ai une erreur 500", 4),
    ("Je dois changer mon adresse mail", 5),
    ("Le code de vérification manque", 8),
    ("Comment exporter en csv ?", 9),
    ("Quelle est la capitale du Pérou ?", None),
    ("Pouvez-vous rembourser mon achat ?", None),
    ("Je veux adopter un chat", None),
]
