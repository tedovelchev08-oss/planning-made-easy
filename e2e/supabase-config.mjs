/**
 * Writes supabase/config.toml for the LOCAL stack the end-to-end tests use:
 * sign-up asks for confirmation, and the emails are the ones in
 * supabase/templates. Run it before `supabase start`.
 *
 * The file is deliberately not in the repo: Supabase's GitHub integration would
 * read it and could apply these local settings to production.
 */
import { readFileSync, writeFileSync } from "node:fs";

const subject = (name) => {
  const s = readFileSync(`supabase/templates/${name}.subject.txt`, "utf8").trim();
  if (s.includes("'")) throw new Error(`${name}: a straight apostrophe would break the TOML string, use ’`);
  return s;
};
const template = (name) => `[auth.email.template.${name}]
subject = '${subject(name)}'
content_path = "./supabase/templates/${name}.html"
`;

writeFileSync("supabase/config.toml", `project_id = "twofold-e2e"

# not the default 54324: that is in the range the system hands out to outgoing
# connections, so now and then it is taken and the stack won't start
[inbucket]
port = 28025

[auth]
site_url = "http://localhost:3000"
additional_redirect_urls = ["http://localhost:3000/**"]

[auth.rate_limit]
email_sent = 1000
sign_in_sign_ups = 1000

[auth.email]
enable_confirmations = true
max_frequency = "1s"

${template("confirmation")}
${template("recovery")}`);
console.log("wrote supabase/config.toml (local tests only, don't commit it)");
