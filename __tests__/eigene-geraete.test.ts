import { NextRequest } from 'next/server';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

const { zaehleAufruf, zaehleAnzeige } = vi.hoisted(() => ({ zaehleAufruf: vi.fn(), zaehleAnzeige: vi.fn() }));
vi.mock('@/lib/statistik/speicher', () => ({ zaehleAufruf, zaehleAnzeige }));

import { POST } from '@/app/api/zaehler/route';
import { EIGENES_GERAET } from '@/lib/statistik/zaehlen';
import { SEITEN_HOST } from '@/lib/zeitung/seite';
import { middleware } from '@/middleware';

const url = (pfad: string) => `https://${SEITEN_HOST}${pfad}`;
const mitPasswort = { host: SEITEN_HOST, authorization: `Basic ${btoa('ich:geheim')}` };

describe('eigene Geräte', () => {
  beforeEach(() => {
    vi.stubEnv('STATISTIK_PASSWORT', 'geheim');
    vi.clearAllMocks();
  });
  afterEach(() => vi.unstubAllEnvs());

  it.each(['/statistik', '/kanal', '/statistik/export.csv'])('%s merkt sich das Gerät nach dem Passwort', (pfad) => {
    const cookie = middleware(new NextRequest(url(pfad), { headers: mitPasswort })).cookies.get(EIGENES_GERAET);
    expect(cookie).toMatchObject({ value: '1', path: '/', httpOnly: true, secure: true });
  });

  it('Leser und falsche Passwörter bekommen kein Cookie', () => {
    const falsch = { host: SEITEN_HOST, authorization: `Basic ${btoa('ich:falsch')}` };
    const antworten = [
      middleware(new NextRequest(url('/'), { headers: { host: SEITEN_HOST } })),
      middleware(new NextRequest(url('/thema/x'), { headers: { host: SEITEN_HOST } })),
      middleware(new NextRequest(url('/statistik'), { headers: { host: SEITEN_HOST } })),
      middleware(new NextRequest(url('/statistik'), { headers: falsch })),
    ];
    for (const a of antworten) expect(a.headers.get('set-cookie')).toBeNull();
    expect(antworten[3].status).toBe(401);
  });

  const melde = (body: object, cookie?: string) =>
    POST(new NextRequest(url('/api/zaehler'), {
      method: 'POST',
      body: JSON.stringify(body),
      headers: { host: SEITEN_HOST, 'user-agent': 'Mozilla/5.0 (iPhone)', ...(cookie ? { cookie } : {}) },
    }));

  it('zählt Leser, aber keine eigenen Geräte (Seiten und Werbung)', async () => {
    await melde({ p: '/', r: '' });
    await melde({ a: 'start', e: 'gesehen', i: 'frei' });
    expect(zaehleAufruf).toHaveBeenCalledTimes(1);
    expect(zaehleAnzeige).toHaveBeenCalledTimes(1);
    await melde({ p: '/', r: '' }, `${EIGENES_GERAET}=1`);
    await melde({ a: 'start', e: 'gesehen', i: 'frei' }, `${EIGENES_GERAET}=1`);
    expect(zaehleAufruf).toHaveBeenCalledTimes(1);
    expect(zaehleAnzeige).toHaveBeenCalledTimes(1);
  });
});
