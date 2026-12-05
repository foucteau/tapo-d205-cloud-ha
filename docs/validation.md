# Vérifier l’installation sans déclencher d’annonce

[Retour au guide d’installation](../README.md) · [Fonctionnement](fonctionnement.md)

1. Ajouter **Tapo D205 V1 Cloud** dans Home Assistant et vérifier qu’une D205 V1 est créée avec l’entité **Appui sur la sonnette**.
   - Sur la fiche de l’appareil, **Inconnu** est normal avant le premier nouvel appui. Après réception, **Sonnette enfoncée** apparaît. Voir la [notice illustrée](installation-illustree.md#5-vérifier-le-premier-appui).
2. Ouvrir **Outils de développement → Événements**, puis écouter `tapo_d205_cloud_ring`. Ne pas configurer d’annonce à ce stade.
3. Noter l’heure de l’appui, appuyer une fois, puis noter quand l’événement arrive dans Home Assistant. `ring_time` est l’horodatage du cloud, et non l’heure de réception de Home Assistant.
4. Laisser expirer l’appel. Le message « coup de sonnette manqué » ne doit pas produire de second événement.
5. Faire deux appuis espacés ; vérifier que deux messages d’appui distincts arrivent si Tapo les enregistre séparément. Passer devant la sonnette sans appuyer : aucun appui ne doit être reçu.
6. Redémarrer Home Assistant : aucun appui historique ne doit être rejoué.

## Si ça ne fonctionne pas

- **Pas de D205 V1 détectée** : vérifiez que le compte saisi est celui qui possède la sonnette et que la version matérielle est bien V1.
- **Connexion refusée** : vérifiez le mot de passe et les demandes de vérification du compte. Aucun contournement de vérification n’est prévu.
- **Aucun appui** : vérifiez qu’il existe une nouvelle sonnerie dans **Notifications → votre sonnette → Messages** dans Tapo. Puis vérifiez l’intervalle de lecture et les journaux de Home Assistant.
- **Appui en retard** : mesurez le délai sur plusieurs appuis. Réduire l’intervalle de lecture ne corrige pas un retard déjà présent dans le cloud.

Pour un [rapport de problème](https://github.com/foucteau/tapo-d205-cloud-ha/issues/new), donnez la version de Home Assistant, le modèle et la version du micrologiciel, le type d’événement et un délai approximatif. Ne joignez ni e-mail, ni mot de passe, ni jeton, ni données brutes.
