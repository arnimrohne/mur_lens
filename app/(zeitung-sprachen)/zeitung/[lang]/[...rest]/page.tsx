import { notFound } from 'next/navigation';

// Unbekannte Adressen (/xyz/…, /fr/xyz) im Rahmen der Zeitung als 404 zeigen, nicht als nackte Fehlerseite.
export default function Unbekannt(): never {
  notFound();
}
