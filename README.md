# Tapo D205 V1 Cloud pour Home Assistant

<img src="custom_components/tapo_d205_cloud/brand/icon.png" alt="Logo : bouton lumineux de la sonnette Tapo D205" width="128">

Intégration non officielle **pour la Tapo D205, version matérielle V1 uniquement**. Elle lit le Centre de notifications du compte TP-Link et transforme les nouveaux `ringEvent` en événements Home Assistant. Elle ne capte ni le flux vidéo ni le micro, et ne demande ni carillon, ni hub, ni téléphone allumé après la configuration.

**État : version de test 0.1.0.** La lecture de messages `ringEvent` a été vérifiée depuis Windows, puis **un appui réel a été reçu dans Home Assistant** avec une Tapo D205 V1 et un compte européen. L'intégration utilise ce même service européen. Les autres régions et versions matérielles ne sont pas validées. Le cloud Tapo et Internet doivent rester accessibles. TP-Link peut modifier cette interface sans préavis.

[Fonctionnement détaillé](docs/fonctionnement.md) · [Test pas à pas](docs/validation.md) · [Signaler un problème](https://github.com/foucteau/tapo-d205-cloud-ha/issues/new)

## Installation HACS

[Suivre la notice illustrée étape par étape](docs/installation-illustree.md)

[Ouvrir ce dépôt dans HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=foucteau&repository=tapo-d205-cloud-ha&category=integration)

1. Ouvrez **HACS** et cliquez sur le **menu ⋮ tout en haut à droite**, dans la barre « Home Assistant Community Store ». Ne prenez pas le menu ⋮ d’une ligne du catalogue.
2. Cliquez sur **Dépôts personnalisés**. Dans **Dépôt**, collez `https://github.com/foucteau/tapo-d205-cloud-ha`. Choisissez **Intégration**, puis cliquez sur **Ajouter**.
3. Recherchez **Tapo D205 V1 Cloud**, ouvrez la fiche et téléchargez l’intégration. Redémarrez Home Assistant.

![Vue anonymisée du haut de HACS : menu vertical à trois points à droite du titre](docs/images/01-menu-hacs.png)

*Capture originale : les éléments personnels sont masqués en blanc.*

Pour une installation manuelle : copiez le dossier `custom_components/tapo_d205_cloud` à l'identique sous `/config/custom_components/`, puis redémarrez Home Assistant.

## Configuration

Dans **Paramètres → Appareils et services → Ajouter une intégration**, sélectionnez **Tapo D205 V1 Cloud**. Entrez l’adresse e-mail et le mot de passe du compte TP-Link lié à la sonnette. L’intégration vérifie l’accès aux messages et que l’inventaire contient une D205 dont la version matérielle commence par 1.

L’adresse e-mail et le mot de passe restent dans l’entrée de configuration Home Assistant. Ce stockage n’est **pas présenté comme un coffre chiffré** : protégez le dossier `.storage` et les sauvegardes. Le jeton de session est conservé en mémoire et ne figure ni dans les événements ni dans les journaux de diagnostic. Les identifiants ne sont transmis qu'en HTTPS au serveur TP-Link européen. Aucun compte de test ni secret n'est inclus.

## Test sans action sur la maison

1. Dans **Outils de développement → Événements**, écoutez `tapo_d205_cloud_ring`.
2. Faites un appui sur la sonnette. Attendez la remontée. Vérifiez qu’un seul événement apparaît, même après l’appel manqué.
3. Vérifiez ensuite que deux appuis espacés produisent deux événements si Tapo publie deux messages distincts. Un passage sans appui ne doit rien déclencher.
4. Redémarrez Home Assistant : les anciennes sonneries ne doivent pas être rejouées.

Vous pouvez utiliser l’entité d’événement créée pour la sonnette ou l’événement du bus, mais n’utilisez pas les deux pour déclencher la même action :

```yaml
alias: Tapo D205 V1 - tracer un appui
triggers:
  - trigger: event
    event_type: tapo_d205_cloud_ring
    # Facultatif en cas de plusieurs sonnettes :
    # event_data:
    #   device_name: "Sonnette entrée"
actions:
  - action: logbook.log
    data:
      name: Sonnette
      message: "Nouvel appui sur la Tapo D205"
mode: queued
```

Le champ `ring_time` donne l’heure de l’événement renvoyée par Tapo (UTC), pas l’heure à laquelle Home Assistant l’a reçu. Le délai dépend du cloud et de la fréquence de lecture (10 secondes par défaut, réglable de 5 à 60 secondes dans les options). La lecture s’arrête si le compte doit être réauthentifié ; les erreurs temporaires espacent les requêtes. Les messages anciens de plus de deux minutes ne sont pas joués après une interruption.

Seul `ringEvent` déclenche une action. Les messages `missRingEvent`, mouvement ou personne sont ignorés. Une fois la première page lue au démarrage, les nouveaux événements sont dédupliqués par appareil et identifiant de message. Le nombre de pages par lecture est limité pour éviter de solliciter excessivement le service.

## Tests et publication

```bash
python -m pip install aiohttp
python -m unittest discover -s tests -v
```

Avant la première version stable, testez l’installation sur Home Assistant avec une D205 V1. Les mises à jour HACS suivent les versions GitHub du dépôt. Pas d’entrée dans le catalogue HACS par défaut à ce stade.

Produit indépendant, sans affiliation avec TP-Link ni Home Assistant.
