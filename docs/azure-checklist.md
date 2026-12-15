# Azure-Checkliste: erstes Deployment

Für Einsteiger mit AZ-900-Wissen. Grundlage: `docs/DEPLOYMENT.md`, `infra/azure/`, `.github/workflows/ci.yml`.

Wichtig vorab:

- Bisher wurde **nichts** in Azure erstellt. Terraform ist nur offline getestet.
- Erst die **Testumgebung (dev)** aufbauen. Dann **Produktion (prod)**.
- Die Befehle sind Bash. Unter Windows: Git Bash oder WSL benutzen.
- Nötige Programme: `az` (Azure CLI), Terraform ≥ 1.9, Docker.

---

## 1. Was ich selbst besorgen muss

| Was | Wofür | Wo anlegen |
|---|---|---|
| **Azure-Subscription** | Alles läuft darin. Du brauchst die Rolle *Owner* (oder *Contributor* + *User Access Administrator*). | [portal.azure.com](https://portal.azure.com) → *Subscriptions* → *Add*. Die ID steht dort (`subscription_id`). |
| **Region** | Ort der Rechenzentren. | Nichts anlegen. Standard ist `germanywestcentral` (Frankfurt). Die Daten bleiben so in Deutschland. |
| **Domain** | z. B. `www.mein-barber.de` und `api.mein-barber.de`. Nur für prod nötig. Dev läuft auf `*.azurecontainerapps.io`. | Bei einem Domain-Anbieter (z. B. IONOS, Strato, Cloudflare). Du brauchst Zugriff auf die DNS-Einträge. |
| **E-Mail / SMTP** | Buchungsmails. Host, Benutzer, Passwort, Absender. | Bei einem Mail-Anbieter (z. B. Resend, Brevo, Mailjet). Oder Azure Communication Services: `email_mode = "acs"` (siehe `DEPLOYMENT.md` → Abschnitt 6). Für prod: SPF, DKIM und DMARC beim DNS-Anbieter eintragen. Für dev: am besten eine Test-SMTP wie Mailtrap. |
| **Cloudflare Turnstile** | Bot-Schutz. Ein *Site Key* (öffentlich) und ein *Secret Key* (geheim). In prod Pflicht. | [dash.cloudflare.com](https://dash.cloudflare.com) → *Turnstile* → *Add site*. Kostenlos. |
| **Admin-E-Mail + Admin-Passwort** | Erster Admin-Login. Passwort mindestens 12 Zeichen. | Selbst ausdenken. Nur als Umgebungsvariable setzen (`TF_VAR_admin_password`). |
| **Alarm-E-Mail** | Bekommt Warnungen (API down, Mail nicht zustellbar). | Ein Postfach, das du liest. |
| **DB-Passwörter, JWT-Schlüssel, Link-Token-Schlüssel** | Datenbank-Logins und Login-Tokens. | **Musst du nicht anlegen.** Terraform erzeugt sie (`random_password`) und speichert sie in Key Vault. |
| **Speicher für den Terraform-State** | Der State enthält Geheimnisse. Er gehört nie in Git. | Mit `az`-Befehlen (siehe Schritt 2 unten). Der Name des Storage-Accounts muss weltweit eindeutig sein. |
| **CI-Identität (OIDC)** | GitHub darf ohne Passwort nach Azure deployen. | Mit `az ad app create …` (siehe `DEPLOYMENT.md` → Abschnitt 4). Eine pro Umgebung. Ihre Object-ID kommt in `ci_principal_id`. |
| **GitHub-Environments `dev` und `prod`** | Darin liegen die Variablen für das Deployment. | GitHub → Repo → *Settings* → *Environments* → *New environment*. Bei `prod` *Required reviewers* einschalten. |
| **GitHub-Variablen** (keine Secrets nötig) | `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID` und alle Werte aus `terraform output ci_variables`: `AZURE_RESOURCE_GROUP`, `ACR_NAME`, `BACKEND_APP_NAME`, `MIGRATE_JOB_NAME`, `FRONTEND_APP_NAME`, `API_URL`, `NEXT_PUBLIC_SITE_URL`, `NEXT_PUBLIC_API_URL`, `NEXT_PUBLIC_TENANT`. Dazu `NEXT_PUBLIC_TURNSTILE_SITE_KEY` und optional GA4/Ads/Meta. | GitHub → Repo → *Settings* → *Environments* → `dev` bzw. `prod` → *Environment variables*. |

Die Pipeline braucht **keine GitHub-Secrets**. Der Login nach Azure läuft über OIDC.

Kein Azure-Thema, aber vor dem Go-live nötig: Impressum, Datenschutz und AGB prüfen lassen (`frontend/src/config/legal.config.ts`). Echte Zahlungen gibt es noch nicht, nur den Demo-Anbieter.

---

## 2. Was noch fehlt oder nur ein Platzhalter ist

### Terraform: `infra/azure/env/dev.tfvars`

| Variable | Aktueller Wert | Was tun |
|---|---|---|
| `backend_image` | `acrbarbershopdevxxxx.azurecr.io/barbershop-backend:sha-0000000` | Platzhalter. Nach dem ersten Image-Push echten Namen eintragen. |
| `frontend_image` | `acrbarbershopdevxxxx.azurecr.io/barbershop-frontend:sha-0000000` | Platzhalter. Wie oben. |
| `smtp_host` | `smtp.example-mail-provider.com` | Platzhalter. Echten SMTP-Host eintragen. |
| `mail_from` | `… <dev@example-barber.de>` | Platzhalter-Domain. Echten Absender eintragen. |
| `admin_email` | `owner@example-barber.de` | Platzhalter. Eigene Adresse eintragen. |
| `alert_email` | `""` (leer) | Leer = keine Alarme. Eigene Adresse eintragen. |
| `smtp_username` | fehlt (Standard `""`) | Ergänzen, falls dein Anbieter einen Benutzer braucht (fast immer). |
| `ci_principal_id` | fehlt (Standard `""`) | Ergänzen, sobald die CI-Identität existiert. |
| `tenant_name` | `The Barber News` | Demo-Name. Bei echtem Shop ändern. |
| `site_domain`, `api_domain` | `""` | Für dev in Ordnung (Azure-Standard-Domain). |

### Terraform: `infra/azure/env/prod.tfvars`

| Variable | Aktueller Wert | Was tun |
|---|---|---|
| `backend_image` | `acrbarbershopprodxxxx.azurecr.io/barbershop-backend:1.0.0` | Platzhalter (`xxxx`). Nach dem ersten Push anpassen. |
| `frontend_image` | `acrbarbershopprodxxxx.azurecr.io/barbershop-frontend:1.0.0` | Platzhalter. Wie oben. |
| `site_domain` | `www.example-barber.de` | Platzhalter. Eigene Domain. |
| `api_domain` | `api.example-barber.de` | Platzhalter. Eigene Domain. |
| `smtp_host` | `smtp.example-mail-provider.com` | Platzhalter. |
| `mail_from` | `… <termine@example-barber.de>` | Platzhalter. |
| `admin_email` | `owner@example-barber.de` | Platzhalter. |
| `alert_email` | `it@example-barber.de` | Platzhalter. |
| `smtp_username` | fehlt | Ergänzen. |
| `ci_principal_id` | fehlt | Ergänzen. |
| `tenant_slug`, `tenant_name` | `the-barber-news`, `The Barber News` | Demo-Werte. Bei echtem Shop ändern. |

### Terraform: Werte ohne Datei (als Umgebungsvariable setzen)

| Variable | Pflicht? | Hinweis |
|---|---|---|
| `TF_VAR_subscription_id` | ja | Hat keinen Standardwert. Oder `-var subscription_id=…`. |
| `TF_VAR_smtp_password` | ja (praktisch) | Nie in eine `.tfvars`-Datei. |
| `TF_VAR_captcha_secret` | in prod ja | Turnstile Secret Key. In dev optional (`allow_missing_captcha = true`). |
| `TF_VAR_admin_password` | nur beim ersten Start | Danach entfernen und neu `apply`. |
| `TF_VAR_rate_limit_redis_url` | nein | Nur bei mehr als 1 Backend-Replica. |

### Terraform: Dateien, die noch fehlen

| Datei | Woher |
|---|---|
| `infra/azure/backend.tf` | `cp backend.tf.example backend.tf` |
| `infra/azure/backend.hcl` | `cp backend.hcl.example backend.hcl`. `storage_account_name` muss weltweit eindeutig sein; `stbarbershoptfstate` ist evtl. schon vergeben. Die Datei ist in `.gitignore`. |

### GitHub (Environment-Variablen)

Im Repo nicht sichtbar, ob sie gesetzt sind. Wahrscheinlich noch nicht, weil nichts deployt ist. Ohne sie baut CI das Frontend mit `http://localhost:…`. Liste siehe Abschnitt 1.

### Frontend (`frontend/.env.example`)

Diese Werte werden beim **Build** fest eingebaut. Für Azure kommen sie aus den GitHub-Variablen oder aus `--build-arg`:

- `NEXT_PUBLIC_SITE_URL`, `NEXT_PUBLIC_API_URL`: zeigen auf `localhost`.
- `NEXT_PUBLIC_TURNSTILE_SITE_KEY`: leer.
- `NEXT_PUBLIC_GA4_ID`, `NEXT_PUBLIC_GOOGLE_ADS_ID`, `NEXT_PUBLIC_GOOGLE_ADS_CONVERSION_LABEL`, `NEXT_PUBLIC_META_PIXEL_ID`: leer (optional).
- `API_URL_INTERNAL`: leer (optional).

### Backend-Umgebungsvariablen

Für Azure setzt Terraform sie alle (aus den tfvars und Key Vault). Du musst nichts von Hand eintragen.

`infra/.env.example` und `infra/.env.prod.example` sind nur für lokal bzw. einen VPS. **Für Azure brauchst du sie nicht.**

---

## 3. Kosten pro Monat (grob)

Schätzung aus `DEPLOYMENT.md` → Costs. Ohne MwSt., Stand 2026. Vorher mit dem [Azure-Preisrechner](https://azure.microsoft.com/pricing/calculator/) prüfen.

### Kleinstes sinnvolles Setup (Größen aus `env/dev.tfvars`)

| Posten | Größe | ca. € / Monat |
|---|---|---|
| Container Apps | Backend 0,5 vCPU / 1 GiB immer an, Frontend skaliert auf 0 | 10–25 |
| PostgreSQL Flexible Server | Burstable B1ms, 32 GiB, 7 Tage Backup | 15–20 |
| Container Registry | Basic | ca. 5 |
| Log Analytics | unter 5 GB, Tageslimit 0,5 GB | 0–10 |
| Verfügbarkeitstest (App Insights) | 3 Orte alle 15 Min. | ca. 10 |
| Key Vault, DNS, VNet | | 1–3 |
| **Summe** | | **ca. 45–70 €** |

- Testumgebung **und** Produktion gleichzeitig in dieser Größe: ca. **90–140 €**.
- `env/prod.tfvars` so wie es ist (Hochverfügbarkeit, große DB): ca. **420–680 €**. Fast alles davon ist die HA-Datenbank. Für einen kleinen Shop reicht am Anfang oft die kleine Größe. Bei prod dann aber `captcha_secret` setzen.

### So sparst du Geld

1. **Testumgebung löschen, wenn du sie nicht brauchst.** Mit dem dev-State aktiv (siehe Schritt 3 unten):
   ```bash
   terraform destroy -var-file=env/dev.tfvars
   ```
   Alle Daten in dev sind dann weg. Später einfach neu aufbauen (Schritte 3–7).
2. **Datenbank pausieren.**
   ```bash
   az postgres flexible-server stop  -g rg-barbershop-dev -n $(terraform output -raw postgres_server_name)
   az postgres flexible-server start -g rg-barbershop-dev -n $(terraform output -raw postgres_server_name)
   ```
   Du zahlst dann keine Rechenzeit, nur den Speicher. Achtung: Azure startet sie nach **7 Tagen** automatisch wieder. Solange sie aus ist, funktioniert das Backend nicht.
3. **Frontend auf 0 skalieren.** In dev schon eingestellt (`frontend_min_replicas = 0`). In prod möglich, aber der erste Aufruf nach einer Pause ist langsam. Das **Backend** kann nicht auf 0 (es führt Hintergrund-Jobs aus). Terraform lehnt das ab.
4. **Budget mit Alarm anlegen.** Portal → *Cost Management* → *Budgets* → z. B. 80 € mit E-Mail-Warnung.
5. **Keine Hochverfügbarkeit am Anfang.** `postgres_high_availability = false` spart etwa die Hälfte der DB-Kosten.

---

## 4. Reihenfolge: erst Test, dann Produktion

Alle Befehle im Ordner `infra/azure`, wenn nicht anders angegeben.

**1. Anmelden und Dienste freischalten (einmal).**
```bash
az login
az account set --subscription <subscription-id>
for p in Microsoft.App Microsoft.OperationalInsights Microsoft.Insights Microsoft.DBforPostgreSQL \
         Microsoft.ContainerRegistry Microsoft.KeyVault Microsoft.Network Microsoft.Communication; do
  az provider register --namespace $p
done
```

**2. Speicher für den Terraform-State anlegen (einmal).** Den Namen `stbarbershoptfstate` ggf. ändern (weltweit eindeutig).
```bash
az group create -n rg-barbershop-tfstate -l germanywestcentral
az storage account create -n stbarbershoptfstate -g rg-barbershop-tfstate -l germanywestcentral \
  --sku Standard_ZRS --min-tls-version TLS1_2 --allow-blob-public-access false --allow-shared-key-access false
az storage container create -n tfstate --account-name stbarbershoptfstate --auth-mode login
az role assignment create --role "Storage Blob Data Contributor" \
  --assignee $(az ad signed-in-user show --query id -o tsv) \
  --scope $(az storage account show -n stbarbershoptfstate -g rg-barbershop-tfstate --query id -o tsv)
az storage account blob-service-properties update -n stbarbershoptfstate -g rg-barbershop-tfstate --enable-versioning true
cp backend.tf.example backend.tf
cp backend.hcl.example backend.hcl
```

**3. Dev: Platzhalter in `env/dev.tfvars` ersetzen (Abschnitt 2), Geheimnisse setzen, Terraform starten.**
```bash
export TF_VAR_subscription_id=<subscription-id>
export TF_VAR_smtp_password=…  TF_VAR_admin_password=…
terraform init -reconfigure -backend-config=backend.hcl -backend-config="key=barbershop-dev.tfstate"
```

**4. Dev: zuerst nur Registry und Umgebung anlegen.**
```bash
terraform apply -var-file=env/dev.tfvars \
  -target=azurerm_container_registry.this -target=azurerm_container_app_environment.this
terraform output -raw acr_name; terraform output site_url; terraform output api_url
```

**5. Dev: erste Images bauen und hochladen.** Danach `backend_image` und `frontend_image` in `env/dev.tfvars` auf diese Namen setzen.
```bash
ACR=$(terraform output -raw acr_name); TAG=dev-1
az acr login -n $ACR
docker build -t $ACR.azurecr.io/barbershop-backend:$TAG ../../backend
docker build -t $ACR.azurecr.io/barbershop-frontend:$TAG \
  --build-arg NEXT_PUBLIC_SITE_URL=$(terraform output -raw site_url) \
  --build-arg NEXT_PUBLIC_API_URL=$(terraform output -raw api_url) \
  --build-arg NEXT_PUBLIC_TENANT=the-barber-news ../../frontend
docker push $ACR.azurecr.io/barbershop-backend:$TAG
docker push $ACR.azurecr.io/barbershop-frontend:$TAG
```

**6. Dev: alles andere anlegen.** Den Plan vorher lesen (ca. 37 Ressourcen).
```bash
terraform plan -var-file=env/dev.tfvars -out=dev.tfplan
terraform apply dev.tfplan
```

**7. Dev: Datenbank-Rollen und Migration, dann prüfen.**
```bash
RG=$(terraform output -raw resource_group)
az containerapp job start -g $RG -n $(terraform output -raw db_init_job_name)
az containerapp job execution list -g $RG -n $(terraform output -raw db_init_job_name) -o table   # warten auf "Succeeded"
sh scripts/run-migrate-job.sh $RG $(terraform output -raw migrate_job_name) \
  $(terraform output -raw acr_login_server)/barbershop-backend:$TAG
curl -fsS "$(terraform output -raw api_url)/actuator/health/readiness"   # {"status":"UP"}
```
Dann im Browser `$(terraform output -raw site_url)/de/account/login` öffnen, einloggen, eine Testbuchung machen. Danach das Admin-Passwort entfernen:
```bash
unset TF_VAR_admin_password && terraform apply -var-file=env/dev.tfvars
```

**8. CI anbinden (optional, aber empfohlen).** OIDC-App anlegen (`DEPLOYMENT.md` → Abschnitt 4), `ci_principal_id` in die tfvars, `terraform apply -var-file=env/dev.tfvars`. Dann `terraform output ci_variables` lesen und die Werte im GitHub-Environment `dev` eintragen. Test: GitHub → *Actions* → *CI* → *Run workflow* → `deploy: dev`.

**9. Prod: Schritte 3 bis 7 wiederholen, mit prod-Dateien.** Vorher alle Platzhalter in `env/prod.tfvars` ersetzen.
```bash
export TF_VAR_smtp_password=…  TF_VAR_captcha_secret=…  TF_VAR_admin_password=…
terraform init -reconfigure -backend-config=backend.hcl -backend-config="key=barbershop-prod.tfstate"
terraform apply -var-file=env/prod.tfvars \
  -target=azurerm_container_registry.this -target=azurerm_container_app_environment.this
# Images bauen wie in Schritt 5, mit TAG=1.0.0 und zusätzlich
#   --build-arg NEXT_PUBLIC_TURNSTILE_SITE_KEY=<site key>
terraform plan -var-file=env/prod.tfvars -out=prod.tfplan
terraform apply prod.tfplan
# DB-Rollen + Migration + curl wie in Schritt 7
```
Wichtig: Immer prüfen, welcher State aktiv ist (`-backend-config="key=…"`), bevor du `apply` oder `destroy` ausführst.

**10. Prod: Domain, Zertifikat, Abschluss.**
```bash
terraform output custom_domain_verification_id
terraform output frontend_default_fqdn; terraform output backend_default_fqdn
```
Beim DNS-Anbieter eintragen: `CNAME www → <frontend fqdn>`, `TXT asuid.www → <verification id>`, und dasselbe für `api` mit der Backend-FQDN. Dann:
```bash
terraform apply -var-file=env/prod.tfvars
az containerapp hostname bind -g $(terraform output -raw resource_group) -n $(terraform output -raw frontend_app_name) \
  --hostname www.<deine-domain> --environment $(terraform output -raw container_app_environment) --validation-method CNAME
az containerapp hostname bind -g $(terraform output -raw resource_group) -n $(terraform output -raw backend_app_name) \
  --hostname api.<deine-domain> --environment $(terraform output -raw container_app_environment) --validation-method CNAME
unset TF_VAR_admin_password && terraform apply -var-file=env/prod.tfvars
```
Danach: GitHub-Environment `prod` mit `terraform output ci_variables` füllen und Required Reviewers setzen. Frontend-Image mit der echten Domain neu bauen (per CI: Tag `v1.0.0` pushen, dann *Run workflow* → `deploy: prod`). Zum Schluss eine echte Testbuchung machen.
