export function PrivacyPage() {
  return (
    <div className="mx-auto max-w-4xl space-y-6 px-6 py-14">
      <h1 className="text-4xl font-extrabold text-white">Privacy Policy</h1>
      <div className="cyber-card space-y-5 p-8 text-sm leading-relaxed text-slate-300">
        <section>
          <h2 className="mb-1 text-lg font-semibold text-white">1. Data Ownership &amp; Isolation</h2>
          <p className="text-slate-400">
            Uploaded images, videos, extracted frames, heatmaps, and PDF reports are strictly scoped
            to your user account. Other standard users cannot view, query, or download your records.
          </p>
        </section>
        <section>
          <h2 className="mb-1 text-lg font-semibold text-white">2. Security Controls</h2>
          <p className="text-slate-400">
            Passwords are hashed using Argon2, API sessions use signed JWT tokens, uploads are
            checked against file signatures (magic bytes) and stored under random UUID filenames, and
            sensitive credentials are never written to audit logs.
          </p>
        </section>
        <section>
          <h2 className="mb-1 text-lg font-semibold text-white">3. Data Deletion</h2>
          <p className="text-slate-400">
            Deleting a detection record from Detection History removes its database entry along with
            associated generated heatmaps, extracted frames, and PDF report files.
          </p>
        </section>
        <section>
          <h2 className="mb-1 text-lg font-semibold text-white">4. Limitations of Automated Analysis</h2>
          <p className="text-slate-400">
            Model predictions and visual explanations are probabilistic research outputs and should
            not be used as sole legal, disciplinary, or forensic evidence.
          </p>
        </section>
      </div>
    </div>
  );
}
