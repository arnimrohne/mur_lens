import { describe, expect, it } from 'vitest';

import { parseSendung } from '@/lib/zeitung/parse-daten';

describe('parseSendung', () => {
  it('übernimmt gültige IDs, Titel und Vorschaubilder vom Daten-Branch', () => {
    const s = parseSendung({
      datum: '2026-12-11',
      titel: { de: 'Nachrichten aus Mauritius · KW 50 · Fr, 11.12.' },
      youtube: { de: 'abcDEF12345', fr: 'kaputt', en: 'xyzXYZ98765' },
      vorschau: {
        de: 'https://raw.githubusercontent.com/arnimrohne/mur_lens/zeitung-daten/bilder/sendung-2026-12-11-de.jpg',
        en: 'https://example.com/bild.jpg',
      },
    });
    expect(s?.video.youtube).toEqual({ de: 'abcDEF12345', en: 'xyzXYZ98765' });
    expect(Object.keys(s?.video.vorschau ?? {})).toEqual(['de']);
    expect(s?.titel.de).toContain('KW 50');
  });

  it('ohne gültiges Datum oder ohne Video keine Sendung', () => {
    expect(parseSendung({ datum: '11.12.2026', youtube: { de: 'abcDEF12345' } })).toBeUndefined();
    expect(parseSendung({ datum: '2026-12-11', youtube: {} })).toBeUndefined();
    expect(parseSendung(null)).toBeUndefined();
  });
});
