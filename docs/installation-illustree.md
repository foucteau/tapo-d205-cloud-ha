# Installer Tapo D205 V1 Cloud avec HACS

[Retour au README](../README.md) · [Fonctionnement](fonctionnement.md) · [Premier test](validation.md)

Les illustrations sont anonymisées ; elles ne montrent pas une configuration complète. L’identifiant de version dans la boîte de téléchargement peut être différent du vôtre.

## 1. Ouvrir les dépôts personnalisés

Dans **HACS**, ouvrez le menu **⋮** de la barre d’en-tête, tout en haut à droite. Choisissez **Dépôts personnalisés**. Ne cliquez pas sur les trois points d’une ligne du catalogue.

<img src="images/02-depots-personnalises.png" alt="Option Dépôts personnalisés dans le menu HACS" width="360">

## 2. Ajouter ce dépôt

Dans **Dépôt**, collez `https://github.com/foucteau/tapo-d205-cloud-ha`. Dans **Type**, choisissez **Intégration**, puis **Ajouter**.

<img src="images/03-ajouter-le-depot.png" alt="Adresse du dépôt GitHub et type Intégration dans le formulaire HACS" width="620">

## 3. Télécharger l’intégration

Recherchez **Tapo D205 V1 Cloud**. Ouvrez sa fiche, cliquez sur **Télécharger** en bas à droite, puis confirmez en cliquant de nouveau sur **Télécharger**.

![Ligne Tapo D205 V1 Cloud dans HACS](images/04-integration-dans-hacs.png)

![Bouton Télécharger en bas à droite de la fiche](images/05-bouton-telecharger.png)

<img src="images/06-confirmer-telechargement.png" alt="Fenêtre de confirmation du téléchargement et consigne de redémarrage" width="620">

## 4. Redémarrer puis ajouter l’intégration

Le téléchargement seul n’active pas l’intégration. Ouvrez **Paramètres → Système** et **redémarrez Home Assistant**. Il n’est pas nécessaire de redémarrer la machine entière.

Quand l’interface est revenue, ouvrez **Paramètres → Appareils et services → Ajouter une intégration**. Recherchez **Tapo D205 V1 Cloud**, puis saisissez l’adresse e-mail et le mot de passe de votre compte **TP-Link/Tapo**, pas ceux de Home Assistant.

Pour vérifier l’appui sans déclencher d’annonce chez vous, suivez le [premier test](validation.md).
