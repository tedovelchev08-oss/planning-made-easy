/**
 * Every email Twofold writes: a letter sliding out of its envelope
 * (public/mail/letter.jpg, art/blender/home/mail_picture.py), in the couple's language.
 *
 * The confirmation and password emails are sent by Supabase, so they live in
 * supabase/templates as Go templates; `node scripts/mail-templates.mjs` writes
 * their pages from `letter()` here, so all of them stay one family.
 * The other six come from `email()`. Nothing sends them yet: that needs the
 * domain and an email provider (docs/GO-LIVE.md, step 2).
 *
 * Kept out on purpose, because an email leaves our house: what a guest wrote,
 * what they eat and their allergies. The email says there is something to read.
 */

const CARD = "#fcf4e6"; // the letter; the page and the letter's 82% width are mail_picture.py's too
const PAGE = "#efe6d6";
const SERIF = "'Cormorant Garamond',Georgia,'Times New Roman',serif";
const SANS = "Helvetica,Arial,sans-serif";

export interface Letter {
  lang: string;
  /** the small line in gold above the title */
  line: string;
  title: string;
  body: string;
  rows?: [label: string, value: string][];
  /** numbered things to do */
  steps?: string[];
  button?: { text: string; href: string };
  /** the address again in full, for a mail app that blocks buttons */
  fallback?: string;
  small?: string;
  foot: string;
  /** what the signature in the picture at the end says, for who can't see it */
  signed: string;
  /** our address without a slash at the end; the picture and the lettering come from it */
  site: string;
}

/** letters that could be markup, and the space French puts before a colon, which must not break the line */
const safe = (s: string) => s.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`).replace(/ (?=[:;!?](\s|$))/g, "&#160;");

/**
 * The page of an email; every word is escaped here, and nowhere else.
 * No padding anywhere: abv.bg's phone app takes it all away (and the <style> with it), so every space is an
 * empty cell or a border, which no mail app touches. Left is said on every line, or abv.bg centres the heading.
 */
export function letter(raw: Letter): string {
  const l = { ...raw, lang: safe(raw.lang), line: safe(raw.line), title: safe(raw.title), body: safe(raw.body), foot: safe(raw.foot), signed: safe(raw.signed), site: safe(raw.site) };
  const table = `role="presentation" cellpadding="0" cellspacing="0" border="0"`;
  const gap = (h: number, span = 1) => `<tr><td${span > 1 ? ` colspan="${span}"` : ""} height="${h}" style="height:${h}px;font-size:1px;line-height:${h}px;">&nbsp;</td></tr>`;
  const text = (font: string, color: string, words: string, more = "") => `<tr><td align="left" style="text-align:left;font:${font};color:${color};${more}">${words}</td></tr>`;
  const ruled = (cells: string) => `<tr><td colspan="2" height="12" style="height:12px;border-top:1px solid #e6dcc8;font-size:1px;line-height:12px;">&nbsp;</td></tr><tr>${cells}</tr>${gap(12, 2)}`;
  const rows = [
    ...(raw.rows ?? []).map(([a, b]) => ruled(`<td align="left" style="text-align:left;font:400 15px/1.4 ${SANS};color:#6a6252;">${safe(a)}</td><td align="right" style="text-align:right;white-space:nowrap;font:400 15px/1.4 ${SANS};color:#1c1a17;">&nbsp;&nbsp;${safe(b)}</td>`)),
    ...(raw.steps ?? []).map((s, i) => ruled(`<td align="left" width="34" style="width:34px;text-align:left;font:italic 400 22px/1 ${SERIF};color:#7a5a20;">${i + 1}</td><td align="left" style="text-align:left;font:400 15px/1.4 ${SANS};color:#1c1a17;">${safe(s)}</td>`)),
  ];
  const href = raw.button && safe(raw.button.href);
  const words = [
    text(`italic 400 19px/1.3 ${SERIF}`, "#7a5a20", l.line), gap(8),
    `<tr><td align="left" style="text-align:left;"><h1 style="margin:0;text-align:left;font:300 38px/1.08 ${SERIF};text-wrap:balance;color:#1c1a17;">${l.title}</h1></td></tr>`, gap(16),
    text(`400 16px/1.6 ${SANS}`, "#3d382f", l.body), gap(24),
    ...(rows.length ? [`<tr><td><table ${table} width="100%">${rows.join("")}</table></td></tr>`, gap(14)] : []),
    ...(raw.button ? [`<tr><td align="center" style="text-align:center;"><table ${table} align="center" style="margin:0 auto;"><tr><td align="center" bgcolor="#0f0e0d" style="background:#0f0e0d;border-radius:2px;"><a href="${href}" style="display:block;border:solid #0f0e0d;border-width:17px 28px;border-radius:2px;background:#0f0e0d;font:400 15px/1.2 ${SANS};color:#f4ecdd;text-align:center;text-decoration:none;">${safe(raw.button.text)}</a></td></tr></table></td></tr>`] : []),
    ...(raw.fallback ? [gap(28), text(`400 13px/1.55 ${SANS}`, "#6a6252", `${safe(raw.fallback)}<br><a href="${href}" style="color:#7a5a20;word-break:break-all;">${href}</a>`)] : []),
    ...(raw.small ? [gap(raw.button ? 22 : 1), `<tr><td height="18" style="height:18px;border-top:1px solid #e6dcc8;font-size:1px;line-height:18px;">&nbsp;</td></tr>`, text(`400 13px/1.55 ${SANS}`, "#6a6252", safe(raw.small))] : []),
    gap(raw.button && !raw.small ? 30 : 22),
  ];
  const side = `<td width="8%" style="width:8%;font-size:1px;">&nbsp;</td>`;
  return `<!doctype html>
<html lang="${l.lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="supported-color-schemes" content="light">
<title>${l.title}</title>
<style>
@font-face{font-family:'Cormorant Garamond';font-style:normal;font-weight:300;src:url("${l.site}/fonts/cormorant-garamond-latin-300-normal.woff2") format("woff2");}
@font-face{font-family:'Cormorant Garamond';font-style:italic;font-weight:400;src:url("${l.site}/fonts/cormorant-garamond-latin-400-italic.woff2") format("woff2");}
</style>
</head>
<body style="margin:0;background:${PAGE};">
<div style="display:none;max-height:0;overflow:hidden;">${l.body}</div>
<table ${table} width="100%" bgcolor="${PAGE}" style="background:${PAGE};"><tr><td align="center">
<table ${table} width="100%" style="max-width:600px;">
<tr><td align="center" style="font:400 24px/2 ${SERIF};letter-spacing:8px;color:#0f0e0d;"><img src="${l.site}/mail/letter.jpg" width="600" alt="TWOFOLD" style="display:block;width:100%;height:auto;border:0;"></td></tr>
<tr><td align="center"><table ${table} width="82%" bgcolor="${CARD}" style="width:82%;background:${CARD};"><tr>${side}<td width="84%" align="left" style="width:84%;text-align:left;"><table ${table} width="100%">
${words.join("\n")}
</table></td>${side}</tr></table></td></tr>
<tr><td align="center" style="font:italic 400 24px/1.4 ${SERIF};color:#7a5a20;"><img src="${l.site}/mail/with-love-${l.lang}.jpg" width="600" alt="${l.signed}" style="display:block;width:100%;height:auto;border:0;"></td></tr>
<tr><td align="center"><table ${table} width="82%" style="width:82%;">${gap(14)}<tr><td align="center" style="text-align:center;font:400 13px/1.6 ${SANS};color:#6a6252;">${l.foot}</td></tr>${gap(40)}</table></td></tr>
</table>
</td></tr></table>
</body>
</html>
`;
}

/** the words of public/mail/with-love-<lang>.jpg (art/blender/home/signature.py writes them) */
const SIGNED: Record<string, string> = { en: "With love, the Twofold family", fr: "Affectueusement, la famille Twofold", de: "Alles Liebe, Ihre Twofold-Familie", es: "Con cariño, la familia Twofold", it: "Con affetto, la famiglia Twofold" };

/** the last words stay together, so that no line ends in one word alone */
const kept = (s: string, words = 1) => { const all = s.split(" "); return all.slice(0, -words - 1).concat(all.slice(-words - 1).join("\u00a0")).join(" "); };

/** the letter Supabase fills in itself: its words are the variables at the top of supabase/templates/*.html */
export const supabaseLetter = () => letter({
  lang: "{{ $lang }}", line: "{{ $line }}", title: "{{ $title }}", body: "{{ $body }}", button: { text: "{{ $button }}", href: "{{ .ConfirmationURL }}" },
  fallback: "{{ $fallback }}", small: "{{ $ignore }}", foot: "{{ $foot }}", signed: "Twofold", site: "{{ .SiteURL }}",
});

/** the same letter without its looks, for mail apps and filters that want plain words */
function plain(l: Letter): string {
  return [
    l.line, l.title, l.body,
    [...(l.rows ?? []).map(([a, b]) => `${a}: ${b}`), ...(l.steps ?? []).map((s, i) => `${i + 1}. ${s}`)].join("\n"),
    l.button && `${l.button.text}: ${l.button.href}`, l.small, l.signed, l.foot,
  ].filter(Boolean).join("\n\n") + "\n";
}

/** what each email needs to know. Days are bare ("2027-05-01"), moments are ISO */
export interface EmailData {
  /** once the address is confirmed */
  welcome: { you: string; partner: string };
  /** `from` is the confirmed address of who invites, never a name they typed: a stranger could write to anyone with that */
  partner: { from: string };
  reply: { guest: string; coming: boolean; people: number; comingSoFar: number; invited: number; note: boolean };
  /** to the couple, a few days before their reply-by day */
  replyBy: { day: string; waiting: number; answered: number };
  receipt: { plan: string; amount: number; currency: string; paid: string; order: string };
  /** `wedding`: theirs was deleted with the account; a partner who leaves doesn't delete it */
  deleted: { wedding: boolean; paid: boolean; support: string };
}

type Words = Omit<Letter, "lang" | "site" | "foot" | "signed" | "button"> & { subject: string; button?: string };
type Say = { [K in keyof EmailData]: (d: EmailData[K], f: Format) => Words } & { foot: string; footElse: string };
interface Format { day: (iso: string) => string; money: (amount: number, currency: string) => string }

const WORDS: Record<string, Say> = {
  en: {
    foot: "You get this email because you plan your wedding with Twofold.",
    footElse: "Twofold, the wedding planner two people share.",
    welcome: (d) => ({
      subject: "Your wedding plan is open", line: "Your wedding plan is open.", title: `Welcome, ${d.you}.`,
      body: "It is made for two: what one of you changes, the other sees at once. Three good things to start with:",
      steps: ["Choose the day", "Add the first guests", `Invite ${d.partner} to plan with you`], button: "Open our plan",
    }),
    partner: (d) => ({
      subject: "Your wedding plan is waiting for you", line: "A plan for two is missing one.", title: "Come and plan it together.",
      body: `${d.from} has started a wedding plan on Twofold and added you as their partner. Sign up with this email address and you’ll share the same guests, budget, tables and invitation.`,
      button: "Join our plan", small: "If you don’t know who this is, ignore this email. Nothing happens until you sign up.",
    }),
    reply: (d) => ({
      subject: d.coming ? `${d.guest}: a yes` : `${d.guest} can’t make it`, line: "A new reply to your invitation.",
      title: d.coming ? `A yes from ${d.guest}.` : `${d.guest} can’t make it.`,
      body: d.note ? "They left you a note. It is waiting in your plan." : "Your guest list is already up to date.",
      rows: [...(d.coming ? [["Seats", `${d.people}`] as [string, string]] : []), ["Coming so far", `${d.comingSoFar} of ${d.invited}`]], button: "See all replies",
    }),
    replyBy: (d, f) => ({
      subject: "Your reply-by day is near", line: "Your reply-by day is near.", title: "A few answers are still missing.",
      body: `You asked your guests to answer by ${f.day(d.day)}. A short word from you usually does it, and a reminder is ready to copy in your plan.`,
      rows: [["Answered", `${d.answered}`], ["Still to answer", `${d.waiting}`]], button: "See who to ask",
    }),
    receipt: (d, f) => ({
      subject: `Your receipt for ${d.plan}`, line: "One payment. Nothing more to pay.", title: `Thank you. ${d.plan} is yours.`,
      body: `Everything in ${d.plan} is open to you both, from now until the wedding and after it.`,
      rows: [[`${d.plan}, one time`, f.money(d.amount, d.currency)], ["Paid", f.day(d.paid)], ["Order", d.order]], button: "Open our plan",
    }),
    deleted: (d) => ({
      subject: "Your Twofold account is deleted", line: "Done, as you asked.", title: "Your account is deleted.",
      body: d.wedding ? "Your wedding, your guest list and everything you uploaded went with it. They can’t be brought back." : "You no longer share the wedding plan. It stays with your partner, as it was.",
      small: `${d.paid ? "We keep a record of your payment, as the law asks, without a link to you or your wedding. " : ""}If this wasn’t you, write to ${d.support} right away.`,
    }),
  },
  fr: {
    foot: "Vous recevez cet e-mail parce que vous préparez votre mariage avec Twofold.",
    footElse: "Twofold, le carnet de mariage que l’on tient à deux.",
    welcome: (d) => ({
      subject: "Votre plan de mariage est ouvert", line: "Le plan de votre mariage est ouvert.", title: `Bienvenue, ${d.you}.`,
      body: "Il est fait pour deux : ce que l’un de vous change, l’autre le voit aussitôt. Trois bonnes façons de commencer :",
      steps: ["Choisir le jour", "Ajouter les premiers invités", `Inviter ${d.partner} à préparer avec vous`], button: "Ouvrir notre plan",
    }),
    partner: (d) => ({
      subject: "Votre plan de mariage vous attend", line: "Un plan pour deux, et il manque quelqu’un.", title: "Préparez-le ensemble.",
      body: `${d.from} a commencé un plan de mariage sur Twofold et vous y a ajouté comme partenaire. Inscrivez-vous avec cette adresse e-mail et vous partagerez les mêmes invités, le même budget, les mêmes tables et la même invitation.`,
      button: "Rejoindre notre plan", small: "Si vous ne savez pas de qui il s’agit, ignorez cet e-mail. Rien ne se passe sans votre inscription.",
    }),
    reply: (d) => ({
      subject: d.coming ? `${d.guest} : c’est oui` : `${d.guest} : ce sera non`, line: "Une nouvelle réponse à votre invitation.",
      title: d.coming ? `${d.guest} : c’est oui.` : `${d.guest} : ce sera non.`,
      body: d.note ? "Un petit mot accompagne la réponse. Il vous attend dans votre plan." : "Votre liste d’invités est déjà à jour.",
      rows: [...(d.coming ? [["Places", `${d.people}`] as [string, string]] : []), ["Présents à ce jour", `${d.comingSoFar} sur ${d.invited}`]], button: "Voir toutes les réponses",
    }),
    replyBy: (d, f) => ({
      subject: "La date limite de réponse approche", line: "La date limite de réponse approche.", title: "Il manque encore quelques réponses.",
      body: `Vous avez demandé à vos invités de répondre avant le ${f.day(d.day)}. Un petit mot de votre part suffit souvent, et un rappel est prêt à copier dans votre plan.`,
      rows: [["Réponses reçues", `${d.answered}`], ["Encore attendues", `${d.waiting}`]], button: "Voir qui relancer",
    }),
    receipt: (d, f) => ({
      subject: `Votre reçu pour ${d.plan}`, line: "Un seul paiement. Rien de plus à payer.", title: `Merci. ${d.plan} est à vous.`,
      body: `Tout ce que contient ${d.plan} vous est ouvert à tous les deux, dès maintenant, jusqu’au mariage et après.`,
      rows: [[`${d.plan}, une seule fois`, f.money(d.amount, d.currency)], ["Payé le", f.day(d.paid)], ["Commande", d.order]], button: "Ouvrir notre plan",
    }),
    deleted: (d) => ({
      subject: "Votre compte Twofold est supprimé", line: "C’est fait, comme demandé.", title: "Votre compte est supprimé.",
      body: d.wedding ? "Votre mariage, votre liste d’invités et tout ce que vous aviez ajouté ont été supprimés avec lui. On ne peut pas les récupérer." : "Vous ne partagez plus le plan de mariage. Il reste à votre partenaire, tel quel.",
      small: `${d.paid ? "Nous gardons une trace de votre paiement, comme la loi le demande, sans lien avec vous ni avec votre mariage. " : ""}Si cela ne vient pas de vous, écrivez tout de suite à ${d.support}.`,
    }),
  },
  de: {
    foot: "Sie erhalten diese E-Mail, weil Sie Ihre Hochzeit mit Twofold planen.",
    footElse: "Twofold, der Hochzeitsplaner für zwei.",
    welcome: (d) => ({
      subject: "Ihr Hochzeitsplan ist offen", line: "Der Plan für Ihre Hochzeit ist offen.", title: `Willkommen, ${d.you}.`,
      body: "Er ist für zwei gemacht: Was einer von Ihnen ändert, sieht der andere sofort. Drei gute Dinge für den Anfang:",
      steps: ["Den Tag wählen", "Die ersten Gäste eintragen", `${d.partner} zum Planen einladen`], button: "Unseren Plan öffnen",
    }),
    partner: (d) => ({
      subject: "Ihr Hochzeitsplan wartet auf Sie", line: "In einem Plan für zwei fehlt noch jemand.", title: "Planen Sie gemeinsam.",
      body: `${d.from} hat auf Twofold einen Hochzeitsplan begonnen und Sie als Partner oder Partnerin eingetragen. Registrieren Sie sich mit dieser E-Mail-Adresse, dann teilen Sie sich Gäste, Budget, Tische und Einladung.`,
      button: "Unserem Plan beitreten", small: "Falls Sie nicht wissen, wer das ist, ignorieren Sie diese E-Mail. Ohne Ihre Registrierung geschieht nichts.",
    }),
    reply: (d) => ({
      subject: d.coming ? `Eine Zusage von ${d.guest}` : `Eine Absage von ${d.guest}`, line: "Eine neue Antwort auf Ihre Einladung.",
      title: d.coming ? `Eine Zusage von ${d.guest}.` : `Eine Absage von ${d.guest}.`,
      body: d.note ? "Es ist eine Nachricht dabei. Sie wartet in Ihrem Plan." : "Ihre Gästeliste ist schon auf dem neuesten Stand.",
      rows: [...(d.coming ? [["Plätze", `${d.people}`] as [string, string]] : []), ["Bisherige Zusagen", `${d.comingSoFar} von ${d.invited}`]], button: "Alle Antworten ansehen",
    }),
    replyBy: (d, f) => ({
      subject: "Ihr Antworttermin rückt näher", line: "Ihr Antworttermin rückt näher.", title: "Ein paar Antworten fehlen noch.",
      body: `Sie haben Ihre Gäste gebeten, bis zum ${f.day(d.day)} zu antworten. Oft genügt ein kurzes Wort von Ihnen, und eine Erinnerung liegt zum Kopieren in Ihrem Plan bereit.`,
      rows: [["Beantwortet", `${d.answered}`], ["Noch offen", `${d.waiting}`]], button: "Ansehen, wer fehlt",
    }),
    receipt: (d, f) => ({
      subject: `Ihr Beleg für ${d.plan}`, line: "Eine Zahlung. Mehr kommt nicht.", title: `Danke. ${d.plan} gehört Ihnen.`,
      body: `Alles in ${d.plan} steht Ihnen beiden offen, von jetzt bis zur Hochzeit und danach.`,
      rows: [[`${d.plan}, einmalig`, f.money(d.amount, d.currency)], ["Bezahlt am", f.day(d.paid)], ["Bestellung", d.order]], button: "Unseren Plan öffnen",
    }),
    deleted: (d) => ({
      subject: "Ihr Twofold-Konto ist gelöscht", line: "Erledigt, wie gewünscht.", title: "Ihr Konto ist gelöscht.",
      body: d.wedding ? "Ihre Hochzeit, Ihre Gästeliste und alles, was Sie hochgeladen haben, wurden mit gelöscht. Sie lassen sich nicht wiederherstellen." : "Sie teilen den Hochzeitsplan nicht mehr. Er bleibt unverändert bei Ihrem Partner oder Ihrer Partnerin.",
      small: `${d.paid ? "Einen Nachweis Ihrer Zahlung bewahren wir auf, wie das Gesetz es verlangt, ohne Verbindung zu Ihnen oder Ihrer Hochzeit. " : ""}Falls Sie das nicht waren, schreiben Sie bitte sofort an ${d.support}.`,
    }),
  },
  es: {
    foot: "Recibes este correo porque preparas tu boda con Twofold.",
    footElse: "Twofold, el plan de boda que se comparte entre dos.",
    welcome: (d) => ({
      subject: "Vuestro plan de boda está abierto", line: "El plan de vuestra boda está abierto.", title: `Hola, ${d.you}.`,
      body: "Está hecho para dos: lo que cambia uno, el otro lo ve al momento. Tres buenas formas de empezar:",
      steps: ["Elegir el día", "Añadir los primeros invitados", `Invitar a ${d.partner} a planear contigo`], button: "Abrir nuestro plan",
    }),
    partner: (d) => ({
      subject: "Vuestro plan de boda te espera", line: "A un plan para dos le falta alguien.", title: "Preparadlo juntos.",
      body: `${d.from} ha empezado un plan de boda en Twofold y te ha añadido como su pareja. Regístrate con esta dirección de correo y compartiréis los mismos invitados, presupuesto, mesas e invitación.`,
      button: "Unirme a nuestro plan", small: "Si no sabes quién es, ignora este correo. No pasa nada hasta que te registres.",
    }),
    reply: (d) => ({
      subject: d.coming ? `${d.guest}: un sí` : `${d.guest}: esta vez no`, line: "Una nueva respuesta a vuestra invitación.",
      title: d.coming ? `${d.guest}: un sí.` : `${d.guest}: esta vez no.`,
      body: d.note ? "La respuesta trae una nota. Os espera en vuestro plan." : "Vuestra lista de invitados ya está al día.",
      rows: [...(d.coming ? [["Plazas", `${d.people}`] as [string, string]] : []), ["Confirmados hasta ahora", `${d.comingSoFar} de ${d.invited}`]], button: "Ver todas las respuestas",
    }),
    replyBy: (d, f) => ({
      subject: "Se acerca la fecha límite de respuesta", line: "Se acerca la fecha límite de respuesta.", title: "Aún faltan algunas respuestas.",
      body: `Pedisteis a vuestros invitados que respondieran antes del ${f.day(d.day)}. Casi siempre basta con unas palabras vuestras, y en vuestro plan hay un recordatorio listo para copiar.`,
      rows: [["Han respondido", `${d.answered}`], ["Faltan por responder", `${d.waiting}`]], button: "Ver a quién preguntar",
    }),
    receipt: (d, f) => ({
      subject: `Vuestro recibo de ${d.plan}`, line: "Un solo pago. Nada más que pagar.", title: `Gracias. ${d.plan} es vuestro.`,
      body: `Todo lo que incluye ${d.plan} está abierto para los dos, desde ahora hasta la boda y después.`,
      rows: [[`${d.plan}, pago único`, f.money(d.amount, d.currency)], ["Pagado el", f.day(d.paid)], ["Pedido", d.order]], button: "Abrir nuestro plan",
    }),
    deleted: (d) => ({
      subject: "Tu cuenta de Twofold está eliminada", line: "Hecho, como pediste.", title: "Tu cuenta está eliminada.",
      body: d.wedding ? "Vuestra boda, la lista de invitados y todo lo que subisteis se han eliminado con ella. No se pueden recuperar." : "Ya no compartes el plan de boda. Se queda con tu pareja, tal como estaba.",
      small: `${d.paid ? "Guardamos constancia de tu pago, como exige la ley, sin relación contigo ni con tu boda. " : ""}Si no has sido tú, escribe enseguida a ${d.support}.`,
    }),
  },
  it: {
    foot: "Ricevi questa email perché organizzi il tuo matrimonio con Twofold.",
    footElse: "Twofold, il piano di matrimonio che si condivide in due.",
    welcome: (d) => ({
      subject: "Il vostro piano di matrimonio è aperto", line: "Il piano del vostro matrimonio è aperto.", title: `Ciao, ${d.you}.`,
      body: "È fatto per due: quello che cambia uno, l’altro lo vede subito. Tre buone cose per cominciare:",
      steps: ["Scegliere il giorno", "Aggiungere i primi invitati", `Invitare ${d.partner} a organizzare con te`], button: "Apri il nostro piano",
    }),
    partner: (d) => ({
      subject: "Il vostro piano di matrimonio ti aspetta", line: "A un piano per due manca qualcuno.", title: "Organizzatelo insieme.",
      body: `${d.from} ha iniziato un piano di matrimonio su Twofold e ti ha aggiunto come partner. Registrati con questo indirizzo email e condividerete gli stessi invitati, budget, tavoli e invito.`,
      button: "Entra nel nostro piano", small: "Se non sai chi sia, ignora questa email. Non succede nulla finché non ti registri.",
    }),
    reply: (d) => ({
      subject: d.coming ? `${d.guest}: un sì` : `${d.guest}: purtroppo no`, line: "Una nuova risposta al vostro invito.",
      title: d.coming ? `${d.guest}: un sì.` : `${d.guest}: purtroppo no.`,
      body: d.note ? "La risposta porta con sé un messaggio. Vi aspetta nel vostro piano." : "La vostra lista degli invitati è già aggiornata.",
      rows: [...(d.coming ? [["Posti", `${d.people}`] as [string, string]] : []), ["Presenti finora", `${d.comingSoFar} su ${d.invited}`]], button: "Vedi tutte le risposte",
    }),
    replyBy: (d, f) => ({
      subject: "Si avvicina la data per rispondere", line: "Si avvicina la data per rispondere.", title: "Manca ancora qualche risposta.",
      body: `Avete chiesto agli invitati di rispondere entro questa data: ${f.day(d.day)}. Di solito bastano due parole vostre, e nel vostro piano c’è un promemoria pronto da copiare.`,
      rows: [["Hanno risposto", `${d.answered}`], ["Mancano ancora", `${d.waiting}`]], button: "Vedi a chi chiedere",
    }),
    receipt: (d, f) => ({
      subject: `La vostra ricevuta per ${d.plan}`, line: "Un solo pagamento. Nient’altro da pagare.", title: `Grazie. ${d.plan} è vostro.`,
      body: `Tutto quello che c’è in ${d.plan} è aperto a tutti e due, da adesso fino al matrimonio e oltre.`,
      rows: [[`${d.plan}, una volta sola`, f.money(d.amount, d.currency)], ["Pagato il", f.day(d.paid)], ["Ordine", d.order]], button: "Apri il nostro piano",
    }),
    deleted: (d) => ({
      subject: "Il tuo account Twofold è stato eliminato", line: "Fatto, come hai chiesto.", title: "Il tuo account è stato eliminato.",
      body: d.wedding ? "Il vostro matrimonio, la lista degli invitati e tutto quello che avevate caricato sono stati eliminati con lui. Non si possono recuperare." : "Non condividi più il piano di matrimonio. Resta al tuo partner, così com’era.",
      small: `${d.paid ? "Conserviamo traccia del tuo pagamento, come chiede la legge, senza alcun legame con te o con il matrimonio. " : ""}Se non sei stato tu, scrivi subito a ${d.support}.`,
    }),
  },
};

/** where each email's button goes */
const TO: Record<keyof EmailData, string> = { welcome: "/planner", partner: "/begin", reply: "/planner/invitation", replyBy: "/planner/invitation", receipt: "/planner", deleted: "" };

/** one email, ready to hand to a provider. `locale` is the wedding's ("fr-FR"); a language we don't speak reads English */
export function email<K extends keyof EmailData>(kind: K, locale: string | undefined, data: EmailData[K], site: string): { subject: string; html: string; text: string } {
  const code = (locale ?? "").slice(0, 2).toLowerCase();
  const lang = code in WORDS ? code : "en";
  const say = WORDS[lang];
  const speak = code === lang && locale ? locale : "en-GB";
  const { subject, button, ...words } = (say[kind] as (d: EmailData[K], f: Format) => Words)(data, {
    day: (iso) => new Intl.DateTimeFormat(speak, { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" }).format(new Date(iso)).replace(/^1 /, lang === "fr" ? "1er " : "1 "),
    money: (amount, currency) => new Intl.NumberFormat(speak, { style: "currency", currency, trailingZeroDisplay: "stripIfInteger" } as Intl.NumberFormatOptions).format(amount),
  });
  const l: Letter = { ...words, line: kept(words.line), lang, site, signed: SIGNED[lang], foot: kept(kind === "partner" || kind === "deleted" ? say.footElse : say.foot, 2), button: button ? { text: button, href: site + TO[kind] } : undefined };
  return { subject: subject.replace(/[\r\n]+/g, " "), html: letter(l), text: plain(l) };
}
