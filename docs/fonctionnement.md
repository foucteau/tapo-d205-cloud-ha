# Comment fonctionne l’intégration

[Retour au guide d’installation](../README.md) · [Procédure de test](validation.md)

## 1. Connexion au compte

Le formulaire Home Assistant demande l’adresse e-mail et le mot de passe du compte TP-Link. Aucun code Wi-Fi, accès local à la sonnette ou compte Home Assistant distant n’est nécessaire. Le secret reste dans l’entrée de configuration locale ; protégez `.storage` et les sauvegardes. La connexion s’effectue par HTTPS avec le serveur européen `eu-wap.tplinkcloud.com`. Le jeton de session reste en mémoire. Aucun secret de signature d’application, jeton Firebase ou fichier de l’application Tapo n’est utilisé.

## 2. Reconnaissance de la D205 V1

L’intégration lit l’inventaire du compte (`getDeviceList`). Elle accepte uniquement les enregistrements dont le modèle est `D205` et dont la version matérielle est `1`, `1.0` ou une version de la même série. Aucune autre caméra ni sonnette n’est ajoutée à Home Assistant.

## 3. Lecture des messages

La requête `getAppNotificationByPage` demande les types `ringEvent` et `missRingEvent` pour éviter de noyer le résultat dans les détections des caméras. L’intégration n’utilise pas la route de journal HACS des S200B/S200D, ni le journal de la carte microSD. Un verrouillage de compte ou une vérification additionnelle peut empêcher la connexion. Les réglages Home Assistant permettent de choisir un intervalle entre 5 et 60 secondes ; par défaut une lecture est demandée toutes les 10 secondes environ. Le nombre de pages par cycle est borné. Les erreurs de réseau espacent les requêtes. En cas d’expiration explicitement signalée, le client tente de renouveler sa session une fois ; si l’authentification est refusée, Home Assistant propose une reconnexion.

## 4. Transformation en appui Home Assistant

La première lecture amorce la liste des messages déjà vus, sans les rejouer. Ensuite, seuls les nouveaux `ringEvent` rattachés à une D205 V1 sont transmis, une fois par identifiant de message et par appareil. Un message trop ancien après une coupure ne lance pas d’annonce. La date de sonnerie fournie par Tapo est ajoutée en UTC. Les résultats se lisent de deux façons :

- L’entité d’événement **Appui sur la sonnette** du périphérique Home Assistant ;
- Le bus Home Assistant, événement `tapo_d205_cloud_ring`, avec `device_name` et `ring_time`.

Dans un essai réel du 5 décembre 2026, le journal a fourni un `ringEvent`, puis un `missRingEvent` 60 secondes plus tard pour le même appui. Ce second événement ne doit jamais provoquer une nouvelle annonce. Cet écart n’est **pas** une mesure de la latence cloud. On ne peut pas garantir qu’une sonnerie ait été livrée si le service ne l’inscrit pas dans son journal.

## Confidentialité et limites

L’intégration n’envoie aucune commande à la sonnette. Elle n’ouvre ni flux vidéo ni audio et ne nécessite aucun accès continu à la batterie. Elle dépend de Tapo et d’Internet. Le service peut changer sans préavis. Pour signaler un problème, ne joignez jamais le JSON brut du compte, les données de l’entrée de configuration ni un jeton.
