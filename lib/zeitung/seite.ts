/**
 * Stammdaten der Website Gazet Morisyen.
 */

export const SEITEN_NAME = 'Gazet Morisyen';
export const SEITEN_URL = 'https://gazet.morisyen.de';
export const SEITEN_HOST = 'gazet.morisyen.de';

/** YouTube-Kanal mit der täglichen Sendung (leer = Link wird nicht angezeigt). */
/** Öffentlicher WhatsApp-Kanal (Deutsch). */
export const WHATSAPP_KANAL = 'https://whatsapp.com/channel/0029VbELJQ0LdQelC923gM2C';

/** Öffentlicher Telegram-Kanal (Deutsch); leer, bis der Kanal angelegt ist. */
export const TELEGRAM_KANAL_LINK: string = '';

export const YOUTUBE_KANAL = 'https://www.youtube.com/channel/UCzsMl1rAgzyy3y2eb04BZPg';

/** Playlist der täglichen Sendung je Sprache. */
export const YOUTUBE_PLAYLISTS = {
  de: 'https://www.youtube.com/playlist?list=PLeLup6StD61s',
  fr: 'https://www.youtube.com/playlist?list=PLR-uk753xli4',
  en: 'https://www.youtube.com/playlist?list=PLPQaMoOwBNx8',
} as const;

export const SEITEN_BESCHREIBUNG =
  'Nachrichten aus Mauritius auf Deutsch, Französisch und Englisch: Politik, Wirtschaft, Gesellschaft, Umwelt, Sport und Kultur, nach Themen gebündelt und dreimal täglich aktualisiert.';

/** Titel und Beschreibung der Startseite je Sprache (Suchmaschinen, Vorschau beim Teilen). */
export const SEITEN_TITEL = {
  de: 'Gazet Morisyen – Nachrichten aus Mauritius',
  fr: "Gazet Morisyen – L'actualité de Maurice",
  en: 'Gazet Morisyen – News from Mauritius',
} as const;

export const SEITEN_BESCHREIBUNGEN = {
  de: SEITEN_BESCHREIBUNG,
  fr: "L'actualité de l'île Maurice en français, anglais et allemand : politique, économie, société, environnement, sport et culture, regroupés par thèmes et mis à jour trois fois par jour.",
  en: 'News from Mauritius in English, French and German: politics, business, society, environment, sport and culture, grouped by story and updated three times a day.',
} as const;

export const NEWSLETTER_BESCHREIBUNG = {
  de: 'Gazet Morisyen per E-Mail: die wichtigsten Nachrichten aus Mauritius, ein- bis dreimal täglich.',
  fr: "Gazet Morisyen par e-mail : l'essentiel de l'actualité de Maurice, une à trois fois par jour.",
  en: 'Gazet Morisyen by email: the main news from Mauritius, one to three times a day.',
} as const;

export const SUCHBEGRIFFE = [
  'Mauritius Nachrichten',
  'Mauritius News',
  'Actualités Maurice',
  'Île Maurice',
  'Rodrigues',
  'Port-Louis',
  'Mauritius Zeitung',
];

/**
 * Angaben für das Impressum (§ 5 DDG, § 18 MStV).
 * Solange hier etwas fehlt, bleibt die Seite für Suchmaschinen gesperrt
 * (noindex), damit kein öffentliches Angebot ohne Impressum entsteht.
 */
export const IMPRESSUM = {
  name: 'Arnim Rohne',
  anschrift: 'Heinrich-von-Stein-Str. 118, 92342 Freystadt',
  email: 'gazet@morisyen.de',
  verantwortlich: 'Arnim Rohne, Heinrich-von-Stein-Str. 118, 92342 Freystadt',
} as const;

export function impressumVollstaendig(): boolean {
  return Object.values(IMPRESSUM).every((wert) => wert.trim() !== '');
}
