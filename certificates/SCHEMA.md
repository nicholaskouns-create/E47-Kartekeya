# Machine certificate schema

[Certificate index](INDEX.md) · [Certificates README](README.md) · [JSON Schema](schema/machine_certificate.schema.json) · [Validator](schema/validate_certificate.py)

This is the single definition of a machine certificate for the E47 repositories. It is the shape of one row of the Supabase table `public.machine_certificates`, checked against the live table on 2026-11-28. The hub (this repository) owns it; the other repositories link here instead of defining their own.

## Fields

| Column | Type | Null | Default | Meaning |
|---|---|---|---|---|
| `id` | uuid, primary key | no | `gen_random_uuid()` | Row id. |
| `certificate_code` | text, **unique** | no | none | Certificate code. New ones use `MC-<FAMILY>-<TOPIC>-<YYYYMMDD>-<NNN>`. Older rows use other prefixes and stay valid. |
| `title` | text | no | none | Human-readable title. |
| `source_artifact_id` | uuid, foreign key to `source_artifacts(id)` | yes | none | The source artifact the certificate is about, if registered. |
| `commit_sha` | text | yes | none | Git commit of the code or data certified. |
| `environment` | jsonb | no | `{}` | Interpreter and library versions, host, method, code hash, source. |
| `residuals` | jsonb | no | `{}` | Measured errors and residuals, recorded as measured. |
| `result` | jsonb | no | `{}` | Outcome: status, per-check or per-slice results, partition, and so on. |
| `valid` | boolean | no | `false` | True only if the certificate passed. |
| `evidence_class` | text | no | `E1` | `E0` exact or formal, `E1` locally executed computation, `E2` classical snapshot, or a combination such as `E0+E1`. |
| `created_at`, `updated_at` | timestamptz | no | `now()` | Managed by the database. |
| `workspace_id` | uuid, foreign key to `city_workspaces(id)` | yes | `city_security.default_workspace_id()` | Owning workspace. |
| `owner_user_id`, `created_by_user_id`, `updated_by_user_id` | uuid, foreign keys to `auth.users(id)` | yes | `auth.uid()` | Ownership and audit. |
| `access_scope` | text | no | `workspace` | One of `private`, `workspace`, `public` (CHECK constraint). |
| `row_version` | bigint | no | `1` | Optimistic version counter. |

Only `certificate_code` and `title` have no default, so those are the only required fields in [the JSON Schema](schema/machine_certificate.schema.json). Everything the database fills in is optional there, so one schema serves both a row about to be inserted and a row read back.

## Conventions

- **Records are recorded, not repaired.** `residuals` holds what was measured. A failing or out-of-tolerance measurement is stored with `valid: false`, not edited to pass.
- **Evidence class spelling.** The table currently holds both `E0 + E1` and `E0+E1`. Use `E0+E1` for new rows; the schema accepts either.
- **Code and operator hashes** go in `environment` (for example `code_sha256`) so a row can be matched to the exact script that produced it.
- **Files.** A certificate committed as a file is a row with the database-managed columns left out. Most older files in this repository, in Identity and in the Pages repository predate this schema and have their own shapes; [INDEX.md](INDEX.md) links to them where they are and does not claim they conform.

## Check a row

```
python certificates/schema/validate_certificate.py row.json        # one row or a JSON list
python certificates/schema/validate_certificate.py rows.jsonl      # one row per line
```

The validator uses the `jsonschema` package if it is installed and otherwise falls back to a built-in check of the same constraints. On 2026-11-28 it accepted 25 randomly sampled live rows and both spectral-fabric sample rows.

## Keeping this in sync

If a column is added or a constraint changes in Supabase, update this file and the JSON Schema in the same pull request.
