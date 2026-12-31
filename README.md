# Sindihan Mo! Online Paputok 2027

![Finale](preview.jpg)

Isang `index.html` lang. Walang back-end, walang ibang file na kailangan. Buksan sa browser o i-drag sa Netlify Drop / Vercel.

**Takbo ng palabas:** sindihan ang lighter → zoom sa pangalan → BOOM → pan out → tatalsik ang baga sa kapitbahay → ulit, anim na paputok → buong barangay → **Goodbye Sarah** → buong Pilipinas → fireworks finale.

**Puwedeng galawin**
- Pindutin ang lighter, o kaladkarin mismo sa dulo ng mitsa
- Pindutin ang langit para magpalipad ng kwitis
- Pindutin ang mga tao, si Aspin, bintana, kampana, parol, at tricycle
- Kaladkarin ang eksena para umikot ang camera
- Eksaktong 12:00 AM ng 2027 (oras sa Pilipinas), kusang lalabas si Goodbye Sarah

## Mabagal o itim ang screen?

Kusang sinusukat ng site ang bilis ng device at pumipili ng kalidad (cellphone, laptop, kahit walang GPU). Kung gusto mong pilitin, idagdag sa dulo ng link: `?q=0` (pinakamagaan) hanggang `?q=3` (pinakamaganda).

## Magdagdag ng sariling paputok

Sa `src/data.js`, magdagdag ng linya sa `PAPUTOK`, tapos:

```
npm install
npm run build
```

## Laman

- `src/` code (Three.js), modelo at texture
- `blender/` mga `.blend` at ang Python scripts na gumawa ng barangay, paputok, tao at ilaw (reference; kailangan ng MakeHuman data para patakbuhin ulit ang `people.py`)

## Lisensya ng ginamit

three.js (MIT), MakeHuman na katawan/damit/buhok (CC0), Lilita One at Bricolage Grotesque (SIL OFL 1.1). Lahat ng tunog ay ginawa sa code.
