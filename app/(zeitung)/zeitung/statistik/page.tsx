import type { Metadata } from 'next';

import { anzeigenErgebnisse, bereich, blaettern, istDatum, letzterUngetrennterTag, ohneAndere, platzAufrufe, rangliste, tageZwischen, verlauf } from '@/lib/statistik/auswertung';
import { TextBlock } from '@/components/zeitung/text-block';
import type { Bereich, Punkt, Zeitraum } from '@/lib/statistik/auswertung';
import { datenbank, ersterTag, ladeTage } from '@/lib/statistik/speicher';
import { ANDERE, mauritiusTag } from '@/lib/statistik/zaehlen';
import { ANZEIGEN } from '@/lib/zeitung/anzeigen';
import { ladeDossiers, ladeZeitung } from '@/lib/zeitung/lade-daten';
import { SEITEN_NAME } from '@/lib/zeitung/seite';

export const dynamic = 'force-dynamic';

export const metadata: Metadata = {
  title: 'Statistik',
  robots: { index: false, follow: false },
};

const ZEITRAEUME: { wert: Zeitraum; text: string }[] = [
  { wert: 'tag', text: 'Tag' },
  { wert: 'woche', text: '7 Tage' },
  { wert: '30', text: '30 Tage' },
  { wert: '365', text: '12 Monate' },
  { wert: 'alle', text: 'Alles' },
];

/** Datum für die Anzeige, z. B. 21.12.2026. */
function datumText(tag: string): string {
  const [j, m, t] = tag.split('-');
  return `${Number(t)}.${Number(m)}.${j}`;
}

const WOCHENTAG = new Intl.DateTimeFormat('de-DE', { weekday: 'long', timeZone: 'UTC' });

/** Zeitraum für die Anzeige, ein einzelner Tag mit Wochentag. */
function bereichText({ von, bis }: Bereich): string {
  return von === bis ? `${WOCHENTAG.format(new Date(`${von}T00:00:00Z`))}, ${datumText(von)}` : `${datumText(von)} bis ${datumText(bis)}`;
}

const zahl = (n: number) => n.toLocaleString('de-DE');
const LAENDER = new Intl.DisplayNames(['de'], { type: 'region' });
const SPRACHEN: Record<string, string> = { de: 'Deutsch', fr: 'Französisch', en: 'Englisch' };
const MONATE = ['Jan', 'Feb', 'Mär', 'Apr', 'Mai', 'Jun', 'Jul', 'Aug', 'Sep', 'Okt', 'Nov', 'Dez'];

function beschriftung(schluessel: string): string {
  const [j, m, t] = schluessel.split('-');
  return t ? `${Number(t)}.${Number(m)}.` : `${MONATE.at(Number(m) - 1)} ${j.slice(2)}`;
}

/** Säulen = Aufrufe, darin dunkler = Besuche. */
function Verlauf({ punkte }: { punkte: Punkt[] }) {
  const breite = 720, hoehe = 220, links = 44, unten = 28, oben = 12;
  const max = Math.max(1, ...punkte.map((p) => p.aufrufe));
  const stufe = 10 ** Math.floor(Math.log10(max));
  const skala = Math.ceil(max / stufe) * stufe;
  const y = (n: number) => oben + (hoehe - oben - unten) * (1 - n / skala);
  const spalte = (breite - links - 8) / Math.max(1, punkte.length);
  const jede = Math.max(1, Math.ceil(punkte.length / 10));
  return (
    <svg className="gz-statistik-verlauf" viewBox={`0 0 ${breite} ${hoehe}`} role="img" aria-label="Aufrufe und Besuche im Verlauf">
      {[0, 0.5, 1].map((a) => (
        <g key={a}>
          <line x1={links} x2={breite - 8} y1={y(skala * a)} y2={y(skala * a)} className="gz-statistik-gitter" />
          <text x={links - 6} y={y(skala * a) + 4} textAnchor="end" className="gz-statistik-achse">{zahl(skala * a)}</text>
        </g>
      ))}
      {punkte.map((p, i) => {
        const x = links + i * spalte + spalte * 0.15;
        const w = spalte * 0.7;
        return (
          <g key={p.schluessel}>
            <title>{`${beschriftung(p.schluessel)}: ${zahl(p.aufrufe)} Aufrufe, ${zahl(p.besuche)} Besuche`}</title>
            <rect x={x} y={y(p.aufrufe)} width={w} height={y(0) - y(p.aufrufe)} rx="2" className="gz-statistik-aufrufe" />
            <rect x={x} y={y(p.besuche)} width={w} height={y(0) - y(p.besuche)} rx="2" className="gz-statistik-besuche" />
            {i % jede === 0 && (
              <text x={x + w / 2} y={hoehe - 8} textAnchor="middle" className="gz-statistik-achse">{beschriftung(p.schluessel)}</text>
            )}
          </g>
        );
      })}
    </svg>
  );
}

function stadtName(wert: string): string {
  const [code, name] = wert.split('|');
  const landName = code === '??' ? 'unbekannt' : LAENDER.of(code) ?? code;
  return !name || name === '?' ? `unbekannt (${landName})` : `${name} (${landName})`;
}

function Liste({ titel, eintraege, name }: { titel: string; eintraege: [string, number][]; name?: (wert: string) => string }) {
  const gesamt = eintraege.reduce((s, [, n]) => s + n, 0) || 1;
  const max = eintraege[0]?.[1] || 1;
  return (
    <section className="gz-statistik-liste">
      <h2>{titel}</h2>
      {eintraege.length === 0 ? (
        <p className="gz-statistik-leer">Noch keine Daten.</p>
      ) : (
        <ol>
          {eintraege.map(([wert, n]) => (
            <li key={wert}>
              <span className="gz-statistik-balken" style={{ width: `${(n / max) * 100}%` }} aria-hidden="true" />
              <span className="gz-statistik-name">{name ? name(wert) : wert}</span>
              <span className="gz-statistik-zahl">{zahl(n)} <small>{Math.round((n / gesamt) * 100)} %</small></span>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}

export default async function Statistik({ searchParams }: { searchParams: Promise<{ zeitraum?: string; von?: string; bis?: string; andere?: string }> }) {
  const { zeitraum: gewaehlt, von: vonParam, bis: bisParam, andere } = await searchParams;
  const heute = mauritiusTag(Date.now());
  const eigen = istDatum(vonParam) && istDatum(bisParam);
  const zeitraum: Zeitraum = eigen
    ? 'eigen'
    : (ZEITRAEUME.map((z) => z.wert) as string[]).includes(gewaehlt ?? '') ? (gewaehlt as Zeitraum) : '30';
  const b = bereich(zeitraum, heute, vonParam, bisParam);
  const verbunden = datenbank() !== null;
  const [gezaehlt, erster, daten, dossiers] = await Promise.all([ladeTage(b.von, b.bis), ersterTag(), ladeZeitung(), ladeDossiers()]);
  const mitAnderen = andere === '1';
  const tage = mitAnderen ? gezaehlt : ohneAndere(gezaehlt);
  const ungetrenntBis = mitAnderen ? undefined : letzterUngetrennterTag(gezaehlt);
  const zusatz = mitAnderen ? '&andere=1' : '';
  const punkte = verlauf(tage, b);
  /** Adresse eines Zeitraums, der die gewählte Einheit behält. Der Anker hält beim Blättern die Position. */
  const adresse = (ziel: Bereich) =>
    `?${eigen ? `von=${ziel.von}&bis=${ziel.bis}` : `zeitraum=${zeitraum}${ziel.bis < heute ? `&bis=${ziel.bis}` : ''}`}${zusatz}#zahlen`;
  const zurueck = blaettern(b, -1, heute, erster);
  const vor = blaettern(b, 1, heute, erster);
  const taegig = punkte[0]?.schluessel.length === 10;

  const titel = new Map<string, string>();
  for (const t of daten.themen) titel.set(`/thema/${t.id}`, t.updates[0]?.titel ?? t.id);
  for (const d of dossiers) titel.set(`/dossier/${d.id}`, `Dossier: ${d.titel.de}`);
  titel.set('/', 'Startseite');
  titel.set('/dossiers', 'Dossier-Übersicht');
  titel.set(ANDERE, 'Interne und sonstige Seiten');
  const seitenName = (pfad: string) => titel.get(pfad) ?? pfad;

  const aufrufe = tage.reduce((s, t) => s + t.aufrufe, 0);
  const besuche = tage.reduce((s, t) => s + t.besuche, 0);
  const anzahlTage = b.von === '' ? Math.max(1, tage.length) : tageZwischen(b.von, b.bis);
  const plaetze = platzAufrufe(tage);
  const anzeigen = anzeigenErgebnisse(tage);
  const anteile = (merkmal: 'land' | 'sprache' | 'geraet', name: (w: string) => string) => {
    const werte = rangliste(tage, merkmal, 1000).filter(([w]) => w !== '??');
    const summe = werte.reduce((s, [, n]) => s + n, 0) || 1;
    return werte.slice(0, 3).map(([w, n]) => `${name(w)} ${Math.round((n / summe) * 100)} %`).join(', ') || 'noch keine Daten';
  };
  const kundenText = `${SEITEN_NAME}, ${b.von === '' ? 'bis' : `${datumText(b.von)} bis`} ${datumText(b.bis)}: ${zahl(besuche)} Besuche und ${zahl(aufrufe)} Seitenaufrufe. Startseite: ${zahl(plaetze.start)} Aufrufe, Dossiers: ${zahl(plaetze.dossier)} Aufrufe. Länder: ${anteile('land', (c) => LAENDER.of(c) ?? c)}. Sprachen: ${anteile('sprache', (s) => SPRACHEN[s] ?? s)}. Geräte: ${anteile('geraet', (g) => g)}. Eigene Zählung ohne Cookies.`;
  const csvQuery = `${b.von === '' ? `?bis=${b.bis}` : `?von=${b.von}&bis=${b.bis}`}${zusatz}`;

  return (
    <main className="gz-rahmen gz-statistik">
      <p><a href="/">← {SEITEN_NAME}</a></p>
      <h1>Statistik</h1>
      <p className="gz-statistik-hinweis">
        Eigene Zählung ohne Cookies, Stand {heute} (Tage nach Mauritius-Zeit). Ein Besuch = Aufruf von außerhalb der
        Gazet; Herkunft, Land und Stadt werden nur für Besuche gezählt. Die Stadt ist ungefähr (bei Handys oft der Sitz des Mobilfunkanbieters).
      </p>
      <p className="gz-statistik-hinweis">
        Dieses Gerät zählt ab jetzt nicht mehr mit. Auf jedem weiteren eigenen Gerät und in jedem Browser reicht es, diese Seite einmal zu öffnen.
      </p>
      {!verbunden && <p className="gz-statistik-leer">Die Datenbank ist noch nicht verbunden (Upstash in Vercel).</p>}

      <nav className="gz-statistik-zeitraum" aria-label="Zeitraum">
        {ZEITRAEUME.map((z) => (
          <a key={z.wert} href={`?zeitraum=${z.wert}${zusatz}`} aria-current={z.wert === zeitraum ? 'page' : undefined}>{z.text}</a>
        ))}
        <a className="gz-statistik-csv" href={`/statistik/export.csv${csvQuery}`}>CSV herunterladen</a>
      </nav>

      <form className="gz-statistik-filter" method="get" aria-label="Zeitbereich wählen">
        <label>Von <input type="date" name="von" defaultValue={b.von} max={heute} /></label>
        <label>Bis <input type="date" name="bis" defaultValue={b.bis} max={heute} /></label>
        {mitAnderen && <input type="hidden" name="andere" value="1" />}
        <button type="submit">Anzeigen</button>
      </form>

      <form className="gz-statistik-schalter" method="get">
        {eigen ? (
          <><input type="hidden" name="von" value={b.von} /><input type="hidden" name="bis" value={b.bis} /></>
        ) : (
          <>
            <input type="hidden" name="zeitraum" value={zeitraum} />
            {b.bis < heute && <input type="hidden" name="bis" value={b.bis} />}
          </>
        )}
        {!mitAnderen && <input type="hidden" name="andere" value="1" />}
        <button type="submit" role="switch" aria-checked={!mitAnderen} aria-describedby="schalter-hinweis">
          <span className="gz-statistik-regler" aria-hidden="true" />
          Interne und sonstige Seiten ausblenden
        </button>
        <p id="schalter-hinweis" className="gz-statistik-hinweis">
          Gemeint sind die WhatsApp-Seite, diese Statistik und unbekannte Adressen.
          {ungetrenntBis && ` Bis ${datumText(ungetrenntBis)} sind nur die Aufrufe genau bereinigt; Besuche, Herkunft, Orte, Geräte und Sprachen enthalten sie zum Teil noch.`}
        </p>
      </form>
      {b.von === '' ? (
        <p className="gz-statistik-hinweis" id="zahlen">Gewählt: alles bis {datumText(b.bis)} ({tage.length} Tage mit Daten).</p>
      ) : (
        <nav className="gz-statistik-blaettern" id="zahlen" aria-label="Zeitraum blättern">
          {zurueck ? (
            <a href={adresse(zurueck)} aria-label={`Zurück: ${bereichText(zurueck)}`}>←</a>
          ) : (
            <span aria-hidden="true">←</span>
          )}
          <p>
            <strong>{bereichText(b)}</strong>
            {b.von !== b.bis && <small>{anzahlTage} Tage</small>}
            {b.bis < heute && !eigen && <a href={adresse({ von: heute, bis: heute })}>Zu heute</a>}
          </p>
          {vor ? (
            <a href={adresse(vor)} aria-label={`Weiter: ${bereichText(vor)}`}>→</a>
          ) : (
            <span aria-hidden="true">→</span>
          )}
        </nav>
      )}

      <div className="gz-statistik-summen">
        <div><strong>{zahl(aufrufe)}</strong><span>Aufrufe</span></div>
        <div><strong>{zahl(besuche)}</strong><span>Besuche</span></div>
        <div><strong>{zahl(Math.round(besuche / anzahlTage))}</strong><span>Besuche pro Tag</span></div>
      </div>

      <section>
        <h2>Verlauf {taegig ? 'pro Tag' : 'pro Monat'}</h2>
        <Verlauf punkte={punkte} />
        <p className="gz-statistik-legende">
          <span className="gz-statistik-punkt gz-statistik-aufrufe" /> Aufrufe <span className="gz-statistik-punkt gz-statistik-besuche" /> Besuche
        </p>
      </section>

      <div className="gz-statistik-raster">
        <Liste titel="Meistgelesen" eintraege={rangliste(tage, 'seite', 20)} name={seitenName} />
        <Liste titel="Herkunft" eintraege={rangliste(tage, 'herkunft')} />
        <Liste titel="Länder" eintraege={rangliste(tage, 'land')} name={(c) => (c === '??' ? 'unbekannt' : LAENDER.of(c) ?? c)} />
        <Liste titel="Städte" eintraege={rangliste(tage, 'stadt', 20)} name={stadtName} />
        <Liste titel="Geräte" eintraege={rangliste(tage, 'geraet')} />
        <Liste titel="Sprachen" eintraege={rangliste(tage, 'sprache')} name={(s) => SPRACHEN[s] ?? s} />
      </div>

      <section className="gz-statistik-werbung" id="werbung">
        <h2>Werbung</h2>
        <div className="gz-statistik-summen">
          <div><strong>{zahl(plaetze.start)}</strong><span>Aufrufe Startseite</span></div>
          <div><strong>{zahl(plaetze.dossier)}</strong><span>Aufrufe aller Dossiers</span></div>
          <div><strong>{zahl(anzeigen.reduce((s, a) => s + a.klicks, 0))}</strong><span>Klicks auf Werbeplätze</span></div>
        </div>
        {anzeigen.length === 0 ? (
          <p className="gz-statistik-leer">Noch keine Daten zu den Werbeplätzen.</p>
        ) : (
          <table>
            <thead><tr><th scope="col">Anzeige</th><th scope="col">Platz</th><th scope="col">Gesehen</th><th scope="col">Klicks</th><th scope="col">Klickrate</th></tr></thead>
            <tbody>
              {anzeigen.map((a) => (
                <tr key={`${a.platz}|${a.id}`}>
                  <th scope="row">{a.id === 'frei' ? 'Freier Platz (Hinweis)' : ANZEIGEN.find((x) => x.id === a.id)?.kunde ?? a.id}</th>
                  <td>{a.platz === 'start' ? 'Startseite' : 'Dossiers'}</td>
                  <td>{zahl(a.gesehen)}</td>
                  <td>{zahl(a.klicks)}</td>
                  <td>{a.gesehen > 0 ? `${((a.klicks / a.gesehen) * 100).toLocaleString('de-DE', { maximumFractionDigits: 1 })} %` : '–'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        <p className="gz-statistik-hinweis">
          Gesehen = mindestens die halbe Fläche war eine Sekunde lang sichtbar, einmal je Seitenaufruf.
        </p>
        <h3>Zahlen für Werbekunden</h3>
        <TextBlock text={kundenText} sprache="de" />
      </section>
    </main>
  );
}
