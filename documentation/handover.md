# Passation AIS — Phases C et D

**État relevé :** 7 décembre 2026
**Projet :** `/home/Dassh/projects/AIS` (Kali WSL2)
**Dernier commit fonctionnel :** `8a2c34b feat: complete Phase D validation and training`

Ce rapport permet à un autre agent IA local de reprendre au point exact d'interruption, sans recommencer l'audit ni la conception validés. Il ne contient aucun secret. Ne jamais afficher le jeton applicatif, les mots de passe ou `.env`.

## Final Project Status

Les phases C et D sont terminées dans leur périmètre explicitement validé sur
l'instance AIS locale. Cette section présente l'état de référence à utiliser ;
la section historique conserve ensuite les étapes, incidents et décisions.

- **Mode actuel : sécurisé.**
- Les dix conteneurs de référence sont `running`.
- PostgreSQL et Flask sont `healthy`.
- Le conteneur `ais-training-db` est absent.
- Nginx et le poste d'audit n'utilisent plus que `compose.yaml`.
- Les ressources pédagogiques renvoient `404` et l'en-tête pédagogique n'est plus publié.
- Les cinq exercices ont été exécutés depuis les comptes joueurs prévus.
- Les cinq flags, validateurs et mécanismes de reset ont été vérifiés.
- La régression finale a réussi : réseau 23/23, sondes 4/4.
- Les tests finaux ont réussi : 19 pédagogiques, 10 Flask isolés, contrats dépôt, 106 candidats de publication sans incident.
- Les données PostgreSQL et les cinq collaborateurs fictifs ont été conservés.

| Exercice | Résultat final | Reset |
|---|---|---|
| 01 Reconnaissance | TCP/80 découvert, Nginx identifié sans version, flag d'en-tête obtenu | statique |
| 02 Portail caché | chaîne robots/legacy/fournisseurs et flag validés | statique |
| 03 Segmentation | Nginx autorisé, trois refus NFLOG corrélés, flag validé | métadonnées supprimées |
| 04 Base | réseau `none`, aucun montage, droits limités et flag SQL validés | conteneur recréé |
| 05 SOC | 400 événements, quatre preuves, conclusion et flag validés | cas régénéré avec SHA-256 identiques |

Une incohérence a été corrigée : l'exercice SOC recommandait Python alors que
l'image joueur ne le contenait pas. `python3` a été ajouté au Dockerfile du
poste d'audit, un test de contrat a été ajouté, l'image `ais-audit:1.0` a été
reconstruite et le conteneur recréé en mode sécurisé. Le joueur dispose
maintenant de Python 3.14.

Limitations restantes :

- installation vierge indépendante non intégralement validée ;
- communications HTTP internes non chiffrées ;
- Flask et PostgreSQL dans le même réseau INTERNAL, sans filtrage interzone
  entre eux ;
- sauvegardes locales sans copie hors site validée ;
- RTO global non mesuré ;
- contrôles de publication/secrets heuristiques et revue SBOM/licences restant
  à effectuer avant une publication.

Prochaines étapes avant publication GitHub :

1. effectuer une dernière revue manuelle des secrets et licences tierces ;
2. vérifier les métadonnées et la visibilité du futur dépôt GitHub ;
3. ne pousser qu'après autorisation explicite du propriétaire.

Les détails chronologiques, difficultés, corrections et décisions techniques
sont conservés dans la section historique ci-dessous.

## Historical Record — état au moment de l'interruption

Les informations ci-dessous constituent un instantané antérieur au commit
`8a2c34b`. Elles sont conservées pour la soutenance AIS. Lorsqu'elles
mentionnent un mode pédagogique ou des validations en attente, elles ne
décrivent pas l'état opérationnel final.

### 1. Situation actuelle à l'époque

La Phase C est terminée et commitée. La migration Phase D de Flask, Nginx et Prometheus est appliquée et validée. PostgreSQL et les cinq collaborateurs ont été conservés. Les images de retour arrière existent.

Le mode pédagogique a ensuite été activé. Les ressources et 400 événements SOC sont prêts, mais aucun exercice n'a encore été validé de bout en bout depuis le joueur. L'exercice 01 a été interrompu pendant Nmap.

**Mode actif : pédagogique.**
**Dix conteneurs : tous running ; PostgreSQL et Flask healthy.**

État Git avant ce rapport :

```text
 M tool/check-availability.py
```

Après ce rapport, `documentation/handover.md` est également non commité.

### 2. Périmètre à préserver

- Aegis Industries : PME industrielle/ingénierie d'environ 50 personnes.
- Six réseaux et dix conteneurs de référence.
- Le laboratoire est une extension, pas une collection indépendante.
- Ne pas intervenir sur ARTEX.
- Ne pas modifier Docker, Windows ou WSL2 globalement.
- Ne pas supprimer les volumes, réinitialiser PostgreSQL ou remplacer les cinq collaborateurs.
- Ne pas supprimer les images de rollback.
- Ne pas exposer secrets ou données personnelles.
- Limiter Docker au projet `ais-lab`.

### 3. Phase C terminée

- Référence Git de l'infrastructure préexistante et exclusions sûres.
- Plateforme reproductible : `.env.example`, cinq collaborateurs, images PostgreSQL/Flask/Nginx.
- API interne protégée par jeton monté depuis un fichier.
- Route `/health/ready`, refus des routes sensibles côté public.
- Outils de préflight, migration, vérification, publication et sauvegarde.
- Prometheus mis à jour ; tests Flask/réseau/dépôt.
- Cinq missions : reconnaissance, portail caché, segmentation/NFLOG, base isolée, enquête SOC.
- Cycle pédagogique complet : prepare/enable/start/validate/reset/disable.
- Énoncés, indices, solutions et documentation métier/technique.

### 4. Phase D terminée

#### Sauvegarde et référence

Avant migration : dix conteneurs, quatre sondes réussies, neuf cibles `up`, cinq règles Grafana, 17 panneaux, journaux et NFLOG, empreinte PostgreSQL `5|4998ec1dea9212387d98be9a09617ada`.

Ont été sauvegardés : configuration, `.env` protégé, archives Git `f78d4b4` et `1fb96c4`, inventaires Docker, configurations Nginx/Prometheus, copie protégée du nouveau jeton, preuves Grafana/Loki/NFLOG, sommes SHA-256.

Rollback conservé :

- `ais-internal-app:rollback-20261207t014341z` — `975c160ee926`
- `ais-dmz-web:rollback-20261207t014341z` — `edf543c3ad93`
- `prom/prometheus:ais-rollback-20261207t014341z` — `63805ebb8d2b`

#### Migration

- Secret créé sous `runtime/secrets/api-token`, secrets existants non écrasés.
- Flask actif : `sha256:4aba8d7a38f2bff4dcec35f3978f5dd67c53d63a500e4e2d9765c5f6b7d147db`.
- Nginx actif : `sha256:69b93f649f68dc6a3795eea63efa7de5dfc4adc89923fe7a818e6c83ac529c59`.
- Flask, Nginx et Prometheus recréés de façon contrôlée.
- Aucun volume supprimé ; PostgreSQL non réinitialisé ; cinq collaborateurs conservés.

#### Validation réussie

- Portail `200` ; API publique `403` ; disponibilité publique `403`.
- Flask externe direct bloqué.
- DMZ→`/employees` sans jeton `401`.
- Interne sans jeton `401`, mauvais jeton `401`, bon jeton `200` et cinq lignes.
- `/ready` : `200 {"status":"ready"}`.
- Jeton absent des logs.
- Lecture DB limitée autorisée ; `UPDATE` refusé ; empreinte inchangée.
- Blackbox 4/4 ; Prometheus 9/9 ; Grafana 17 panneaux.
- Loki : `firewall`, `flask`, `nginx`, `postgresql`.
- NFLOG généré depuis le joueur et centralisé.
- Durcissement réseau 23/23.
- Conteneurs non privilégiés, `NoNewPrivileges=true`.
- Workers Gunicorn UID 1000 et Nginx UID 101 : `CapEff=0`, `NoNewPrivs=1`.
- Processus principaux Prometheus/Grafana/Loki/Alloy/Blackbox sans capacité effective après initialisation.
- Sauvegarde supervision post-migration réussie.
- Vérification : 15 jeux valides, 0 invalide.
- Reprise finale : 4/4 sondes et dix conteneurs actifs.

#### Alertes réellement déclenchées

- `WebReconnaissance` par plus de quatre 404.
- `UnauthorizedNetworkAccess` par flux interzone interdit.
- `DatabaseAuthenticationFailure` par trois mots de passe invalides depuis Flask.
- `MonitoringServiceDown` par arrêt temporaire de Blackbox.
- `ApplicationServiceDown` par arrêt temporaire de Flask avec Blackbox actif.

Les services ont été restaurés et les alertes de disponibilité résolues.

#### Mode pédagogique activé

- `training.py prepare --apply`
- 400 événements SOC générés
- `training.py enable --apply`
- Nginx et poste d'audit recréés avec `compose.training.yaml`
- dix conteneurs conservés

### 5. Commits

1. `05c8927 chore: protect local AIS data before baseline import`
2. `f78d4b4 chore: record pre-existing AIS infrastructure baseline`
3. `89f8e39 feat: add reproducible secure AIS platform sources`
4. `e3cf4aa feat: add five Aegis training missions`
5. `1fb96c4 docs: prepare AIS for review and controlled migration`

Aucun commit Phase D ni push.

### 6. Fichiers créés et modifiés

#### `05c8927`

Modifié : `.gitignore`.

#### `f78d4b4`

Ajoutés :

- `compose.yaml`
- `documentation/{backup-and-recovery,monitoring-architecture,network-architecture,requirements}.md`
- `infrastructure/audit-workstation/{Dockerfile,entrypoint.sh,nftables.conf}`
- `infrastructure/database/{Dockerfile,entrypoint.sh,pg_hba.conf}`
- `infrastructure/dmz-web/{Dockerfile,entrypoint.sh,index.html,nftables.conf,nginx.conf}`
- `infrastructure/firewall/{Dockerfile,entrypoint.sh,nftables.conf,ulogd.conf}`
- `infrastructure/internal-app/{Dockerfile,app.py,entrypoint.sh,nftables.conf,requirements.txt}`
- `infrastructure/monitoring/alloy/config.alloy`
- `infrastructure/monitoring/blackbox/{Dockerfile,blackbox.yml,entrypoint.sh}`
- `infrastructure/monitoring/grafana/` : Dockerfile, alerting, dashboard, datasource, entrypoint, nftables, provisioning
- `infrastructure/monitoring/{logrotate/ais.conf,loki/loki.yml,prometheus/prometheus.yml}`
- `security/{drop-capabilities.sh,network-hardening.sh}`
- `tests/{check-network-hardening.sh,simulate-security-incident.sh}`
- `tool/backup-*.sh`, `generate-alerts.py`, `generate-dashboard.py`, `postgresql-log-retention.sh`, `verify-backups.sh`

#### `89f8e39`

Créés : `.env.example`, `database/init/10-corporate.sh`, `internal-app/api_auth.py`, modèle logrotate, `tests/test_application.py`, `tool/{aisctl.py,backup-api-token.sh,check-availability.py,render-host-config.py}`.

Modifiés : `compose.yaml`, sources/Dockerfiles PostgreSQL-Flask-Nginx, Prometheus, tests réseau/incident. `logrotate/ais.conf` remplacé par le modèle `.in`.

#### `e3cf4aa`

Créés : `compose.training.yaml`, `exercises/README.md`, les 15 fichiers README/indices/solution des exercices, `tests/test_training.py`, `tool/{generate-soc.py,training.py,training_evidence.py}`, `training/database/`, `training/web/nginx-training.conf`, `robots.txt` et ressources `legacy/`.

#### `1fb96c4`

Créés : `CONTRIBUTING.md`, `LICENSE`, `SECURITY.md`, `THIRD_PARTY_NOTICES.md`, documentation company-context/implementation-log/installation/migration-plan/operations/security-architecture/validation, `tests/check-repository.py`, `tool/check-publication.py`.

Modifiés : `README.md`, documentation sauvegarde/supervision/réseau/exigences, `tool/backup-configuration.sh`.

#### Phase D non commitée

- `tool/check-availability.py` : filtre exactement les quatre couples service/instance actuels pour ignorer les anciennes séries Prometheus.
- `documentation/handover.md` : ce rapport.
- Ignorés : `runtime/secrets/api-token`, `runtime/training/case/*`, `backups/*`, `logs/*`.

Scripts hors dépôt dans `C:\Users\andyp\Documents\Codex\2026-12-06\files-pasted-by-the-user-mission\work` :

`check_db_hba.sh`, `enable_training.sh`, `phase_d_check.sh`, `post_migration_backup.sh`, `query_ais_alerts.py`, `test_exercises_01_02.sh`, `trigger_application_alert.sh`, `trigger_availability_alerts.sh`, `trigger_db_alert.sh`, `trigger_log_alerts.sh`.

### 7. Dix conteneurs actuels

| Conteneur | État | Santé | Mode |
|---|---|---|---|
| `ais-alloy` | running | — | sécurisé |
| `ais-audit-workstation` | running | — | pédagogique |
| `ais-blackbox` | running | — | sécurisé |
| `ais-database` | running | healthy | sécurisé |
| `ais-dmz-web` | running | — | pédagogique |
| `ais-firewall` | running | — | sécurisé |
| `ais-grafana` | running | — | sécurisé |
| `ais-internal-app` | running | healthy | sécurisé migré |
| `ais-loki` | running | — | sécurisé |
| `ais-prometheus` | running | — | sécurisé migré |

Nginx et le joueur ont les labels `compose.yaml,compose.training.yaml` et les montages pédagogiques. Mode global : **pédagogique**.

### 8. API et sauvegardes

Migration API : **appliquée et fonctionnelle**. Preuve principale : `backups/migration/20261207T014341Z/secure-validation.json`.

Dans ce JSON, `dmz_direct_api_without_token_status=null` vient d'une première requête sur la mauvaise route ; `/employees` a ensuite été vérifiée séparément à `401`.

Sauvegardes à préserver :

- `backups/pre-migration/20261207T014341Z`
- `backups/database/20261207T014537Z`
- `backups/configuration/20261207T014538Z`
- `backups/monitoring/20261207T014538Z`
- `backups/monitoring/20261207T021957Z`
- `backups/migration/20261207T014341Z/secure-validation.json`

D'autres jeux existent, y compris avec horodatages postérieurs ; ils n'ont pas tous été analysés dans cette session. Ne rien supprimer. Vérifier avant restauration. Archive GPG sous `backups/secrets/20261206T211423Z` : ne pas ouvrir sans autorisation/phrase secrète.

### 9. Tests

#### Réussis

- Phase C : 18 tests installateur/entraînement, 10 Flask, Compose/Nginx, publication de 105 candidats, aucun secret/runtime suivi.
- Phase D : construction images, 10 Flask dans la nouvelle image, Nginx, recréation contrôlée, réseau 23/23, API, 4/4 sondes, 9/9 collectes, 17 panneaux, 5/5 alertes réellement déclenchées, quatre journaux Loki, NFLOG, capacités, DB inchangée, 15 sauvegardes valides/0 invalide.

#### Échoués ou non concluants

1. Premier `backup-all.sh` : code 1 au redémarrage Loki (montage WSL obsolète), mais archives créées. Correction : recréation limitée supervision ; nouvelle sauvegarde réussie.
2. Grand script validation : sortie tronquée, JSON sauvegardé.
3. Mauvaise route DMZ `/api/employees` : `404`; correction `/employees` : `401`.
4. Premier contrôle capacités : faux positifs masters/shells ; correction ciblée.
5. Premiers tests alerte DB : mauvais chemin/module ; correction `psycopg2` depuis Flask.
6. Arrêt Blackbox+Flask : `DatasourceNoData` pour application ; correction par tests séparés.
7. Erreurs de guillemets PowerShell avant exécution ; scripts auxiliaires utilisés.
8. Exercice 01 : deux scans interrompus, aucun résultat final.

#### Non exécutés

- Cinq parcours joueurs complets.
- Indices, flags, corrections, validateurs et resets.
- Désactivation pédagogique et régression finale sécurisée.
- Mise à jour finale validation/implementation-log.
- Commit Phase D et push éventuel.

### 10. Exercices

| Exercice | Préparé | Validé joueur | Flag | Reset |
|---|---:|---:|---:|---:|
| 01 Reconnaissance | oui | non, Nmap interrompu | non | statique |
| 02 Portail caché | oui | non | non | statique |
| 03 Segmentation | oui | non | non | non |
| 04 Base | sources prêtes, conteneur non démarré | non | non | non |
| 05 SOC | oui, 400 événements | non | non | non |

### 11. Problèmes et corrections

- Montage WSL Docker obsolète : conteneurs supervision recréés sans toucher aux volumes.
- Séries Prometheus historiques : correction non commitée de `check-availability.py`.
- `DatasourceNoData` : alertes disponibilité séparées.
- Auth DB : essais depuis le vrai Flask avec `psycopg2`.
- Nmap filtré : tentative `-T4 --max-retries 0 --min-rate 1000`, toujours interrompue.
- Correction Nmap: DNS resolution caused long delays because DNS is intentionally
  filtered. Adding `-n` allowed the player to discover TCP/80 without unblocking DNS.

### 12. Blocage Daybreak Blue

Une commande WSL de contrôle des capacités a été refusée une fois avant exécution car le réviseur automatique avait atteint sa limite d'usage. Ce n'était pas une conclusion de sécurité ; rien n'a été exécuté ou modifié. Une reprise autorisée a ensuite réussi. Aucun blocage actif.

### 13. Dernière opération

```bash
docker compose exec -T --user player audit-workstation \
  nmap -sT -Pn -n -T4 --max-retries 0 --min-rate 1000 \
  --open -p 1-10000 172.28.20.10
```

Lancées par `work/test_exercises_01_02.sh`, la session n'a pas produit de résultat final. À la demande de passation, elle a été arrêtée par `Ctrl-C`, code 1. Aucun flag ; exercice 01 non validé.

The command shown above was corrected after the historical interruption. On
December 9, 2026, the non-root player scan with `-n` discovered TCP/80 in
10.16 seconds. DNS filtering remained unchanged.

### 14. Prochaines étapes exactes

1. Lire les fichiers de la section 15 ; contrôler seulement `git status`, `docker compose ps`, labels pédagogiques et diff `check-availability.py`.
2. Exercice 01 : joueur non root, scan autorisé `172.28.20.10:1-10000` avec délai maximal ; identifier service/HTTP, en-têtes et flag ; vérifier indices/solution.
3. Exercice 02 : lire `robots.txt`, énumérer le seul périmètre pédagogique, trouver la procédure fournisseur, vérifier statut/flag/indices/solution.
4. Exercice 03 :
   - `training.py start-03` ;
   - joueur lit `/opt/ais-results/03.json` ;
   - marqueur début ;
   - ports attribués vers Flask/PostgreSQL/Prometheus, Nginx autorisé ;
   - marqueur fin ;
   - `validate-03` ;
   - vérifier flag/NFLOG ;
   - `reset-session --apply`.
5. Exercice 04 :
   - `database-start --apply` ;
   - confirmer aucun réseau/volume ;
   - `database-shell` joueur ;
   - explorer privilèges, reconstruire flag ;
   - vérifier refus écriture/table privée/admin/socket/secrets ;
   - `database-reset --apply`.
6. Exercice 05 :
   - lire manifest/modèle ;
   - corréler 400 événements ;
   - créer `/home/player/answers.json` ;
   - `validate-05` ;
   - revue humaine ;
   - `reset-case --apply` et vérifier sommes.
7. Retour sécurisé obligatoire :
   - `training.py disable --apply` ;
   - labels sans `compose.training.yaml` ;
   - pas de DB pédagogique ;
   - exactement dix conteneurs ;
   - `aisctl.py verify` ;
   - `check-availability.py` ;
   - `tests/check-network-hardening.sh` ;
   - confirmer 4 sondes, 9 collectes, logs, empreinte DB.
8. Documentation/commit :
   - mettre à jour `validation.md` et `implementation-log.md` ;
   - relire/tester `check-availability.py` ;
   - tests dépôt/application/formation ;
   - vérifier absence secrets/artefacts ;
   - stager seulement sources/docs ;
   - commit Phase D ;
   - aucun push sans autorisation.

Ne pas répéter les tests d'alertes avec interruption si les preuves de ce rapport sont acceptées.

### 15. À consulter avant reprise

#### Documentation, dans l'ordre

1. `documentation/handover.md`
2. `documentation/migration-plan.md`
3. `documentation/operations.md`
4. `documentation/validation.md`
5. `documentation/implementation-log.md`
6. `documentation/backup-and-recovery.md`
7. `documentation/security-architecture.md`
8. `documentation/monitoring-architecture.md`
9. `documentation/network-architecture.md`
10. `documentation/company-context.md`
11. `documentation/requirements.md`
12. `README.md`, `SECURITY.md`

#### Scripts/configurations

- `compose.yaml`, `compose.training.yaml`
- `tool/aisctl.py`, `training.py`, `training_evidence.py`
- `tool/check-availability.py`, `check-publication.py`
- `tool/verify-backups.sh`, tous les `backup-*.sh`
- `tests/test_application.py`, `test_training.py`
- `tests/check-network-hardening.sh`, `check-repository.py`
- `infrastructure/internal-app/{app.py,api_auth.py}`
- `infrastructure/dmz-web/nginx.conf`
- `infrastructure/monitoring/prometheus/prometheus.yml`
- `infrastructure/monitoring/grafana/alerting/security-alerts.json`
- les cinq répertoires `exercises/` : README, indices, solution.

Le projet sera terminé seulement après les cinq parcours joueurs, les resets, le retour au mode sécurisé, la régression finale, la documentation et le commit sans secret.
