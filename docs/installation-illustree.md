# Installer Tapo D205 V1 Cloud avec HACS

[Retour au README](../README.md) · [Fonctionnement](fonctionnement.md) · [Premier test](validation.md)

Les captures sont des écrans d’origine. Des rectangles blancs opaques masquent les détails personnels, les champs sensibles et les éléments propres à l’installation.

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

<img src="images/07-appareils-et-services.png" alt="Dans Paramètres, choisir Appareils et services" width="650">

<img src="images/08-ajouter-integration.png" alt="Bouton Ajouter une intégration" width="300">

<img src="images/09-selection-integration.png" alt="Sélectionner Tapo D205 V1 Cloud dans les résultats" width="620">

<img src="images/10-compte-tapo-exemple.png" alt="Formulaire de connexion Tapo, champs sensibles masqués" width="620">

Cliquez sur **Valider**, puis ouvrez la fiche de la sonnette. Son nom initial est celui que vous lui avez donné dans Tapo : l’intégration le lit dans l’inventaire du compte TP-Link, pas dans les notifications. Vous n’avez pas besoin de renommer votre sonnette pour que les appuis remontent.

## 5. Vérifier le premier appui

Sur la fiche, repérez **Événements → Appui sur la sonnette**. L’état **Inconnu** est normal tant qu’aucun nouvel appui n’a été reçu depuis la configuration.

<img src="images/11-avant-premier-appui.png" alt="Avant le premier appui : état Inconnu" width="520">

Appuyez une fois sur la sonnette. Quand l’événement arrive, la fiche indique **Sonnette enfoncée**. Cette étape a été vérifiée sur une D205 V1 réelle.

<img src="images/12-appui-recu.png" alt="Après un appui reçu : état Sonnette enfoncée" width="520">

Pour vérifier également l’absence de doublons et préparer une automatisation, suivez le [premier test](validation.md).
