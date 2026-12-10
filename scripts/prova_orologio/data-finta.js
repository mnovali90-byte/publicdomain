// Orologio finto per node (prova a vuoto): DATA_FINTA in UTC.
const f = process.env.DATA_FINTA;
if (f) {
  const scarto = Date.parse(f + "Z") - Date.now();
  const Vera = Date;
  class Finta extends Vera {
    constructor(...a) { if (a.length) super(...a); else super(Vera.now() + scarto); }
    static now() { return Vera.now() + scarto; }
  }
  globalThis.Date = Finta;
}
