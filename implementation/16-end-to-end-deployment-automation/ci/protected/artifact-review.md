# Encrypted plan review and recovery

Saved Terraform plans may include sensitive values and backend settings. Never upload unencrypted plans, plan JSON, state, provider directories, customer variables or logs. The runner creates a ZIP containing the binary saved plan, human-readable review text and a manifest; it encrypts the ZIP with OpenSSL CMS AES-256-GCM to an approved X.509 RSA certificate. Only plan.cms is uploaded, with one-day artifact retention. The digest of encrypted bytes and binary plan are passed as job outputs. No plaintext plan is written to job summaries. Use private, ephemeral hosted runners and disable debug logging. Protected logs and plan data can still be accessible to authorized GitHub admins; review retention, access and organizational compliance.

Generate and provision the certificate/key using the customer's approved PKI and restricted vault, independently of the repository. Use a current valid RSA certificate (at least 2048 bits or customer stronger standard) suitable for encryption; restrict the private key to the approved apply environment and independent authorized reviewers through controlled key custody. Do not generate or commit customer keys as part of CI. Use separate keys for dev and prod. Rotate and remove old secrets according to policy; review certificate fingerprint before use. The key is for plan encryption/decryption, not Azure authentication.

During the same plan-apply workflow run, an independent reviewer downloads the encrypted artifact, verifies its SHA-256 against the plan job summary, and decrypts locally in restricted storage. For example (the reviewer already has approved certificate and private key files):

```bash
umask 077
sha256sum plan.cms
openssl cms -decrypt -binary -inform DER -in plan.cms -recip approved-cert.pem -inkey restricted-key.pem -out plan.zip
# Inspect archive membership before extraction. Only the three documented members are expected.
unzip -l plan.zip
unzip -p plan.zip review.txt > review.txt
unzip -p plan.zip manifest.json > manifest.json
unzip -p plan.zip approved.tfplan | sha256sum
```

Review all exact planned changes in review.txt and verify the binary plan digest, manifest, run ID, commit, environment, input/lock hashes and approved change reference. Bind the change record to the reviewed digest and run. Approve the apply job only in the same workflow run and only after reviewing the full plan. Plan-only mode never applies; a new run creates a new digest and needs a new review. Re-runs are blocked to avoid stale artifact/approval reuse. Delete local decrypted material through approved restricted-data handling. Never use an expired or compromised key.

Apply downloads the same-run named artifact, checks ciphertext SHA-256, decrypts, checks the expected binary plan hash and manifest against regenerated inputs, the committed lock and run context, then checks the plan actions again. Terraform applies the saved plan, never a newly generated plan. This is integrity binding within a trusted GitHub workflow, not a digital signature by a reviewer or independent approval authentication. Protect the workflow code, environment and reviewer identities. Terraform's state-lock and stale-plan checks still apply; do not force-unlock or bypass them.

If planning or apply fails, no detailed sensitive Terraform logs are published; reproduce diagnostics in an authorized restricted environment. An apply failure or a subsequent verification failure may leave actual deployed resources. Reconcile state and resources, preserve approved evidence and use a new reviewed run only after recovery approval. No automatic retries, rollback or destruction. Artifact expiration while waiting for approval means start a new reviewed run. Successful verification exit is not evidence that every connector is healthy or customer acceptance complete.
