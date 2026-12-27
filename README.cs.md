<div align="center">

<img src="NIC-Heimdall.svg" width="200"/>

★ N.I.C. ★

# NIC-Heimdall

[English](README.md) · **Čeština** · [Русский](README.ru.md)

**Plně modulární měřicí systém pro sledování země, vzduchu a ionosféry** — jeden společný základ a k
němu jen ty měřicí moduly, které místo potřebuje.

[![License: MIT](https://img.shields.io/badge/License-MIT-red.svg)](https://opensource.org/licenses/MIT)
[![License: CERN-OHL-P v2](https://img.shields.io/badge/License-CERN--OHL--P%20v2-red.svg)](https://ohwr.org/cern_ohl_p_v2.txt)
![Version: 0.6.1 — concept](https://img.shields.io/badge/version-0.6.1%20concept-blue.svg)

</div>

> ⚠️ **Koncept 0.6.1:** architektura, přenosový protokol a archiv jsou propracované do hloubky,
> archiv a přenositelné knihovny firmwaru jsou napsané a otestované na počítači; nic nebylo
> postaveno ani spuštěno na hardwaru: žádná deska nebyla vyrobena, žádný senzor kalibrován, vrstva
> firmwaru u desek není napsaná.

## Co to je

**Základ** tvoří řídicí jednotka, přesné hodiny, napájení a sběrnice. K němu se připojují **měřicí
moduly**: otřesy, blesky, počasí, záření, magnetické pole, ionosféra, tlak na mořském dně.

- **Osadí se jen to, co místo potřebuje.** Moduly jdou přidat, odebrat nebo vyměnit a zbytek stanice
  zůstane stejný.
- **Jeden čas.** Moduly na hlavní sběrnici běží na společných hodinách s přesností ±1 µs, takže
  jejich data jdou přímo porovnat; pomalá čidla, třeba počasí, dostanou čas při čtení.
- **Od malé sestavy po síť.** Stejné desky a stejný program slouží jedné stanici i stovkám.
- **Běžné součástky a otevřený návrh.** Data se předávají sítím, které už existují.

**Stanice je jedna skříň a ty frontendy, které daná lokalita potřebuje.** Uvnitř skříně: centrála
(Mayak), hodiny (Kronos), jedna nebo více karet (Bifrost / Argus), převodník BMS/MPPT (Hermes),
baterie a solární nabíječ. Každý kabel, který opouští skříň, prochází deskou Galvani — izolace,
přepěťová ochrana a napájení. Venku: jednotky, každá vlastní deska ve vlastní krabici, zavěšené na
odbočce bod–bod (měď do 500 m, dál sklo), plus kupované senzory na větvích ModBus (arm) Palatine.
**Vyměňte frontendy a je to jiný přístroj na stejné sběrnici a se stejným kódem.** Členství v síti
je vlastností nasazení, ne stanice: data se předávají sítím, které už existují (`core/INTEROP.md`).

```
   sky
    │
    ▼
 ┌────────┐   PPS + label   ┌────────┐   4 trunks   ┌──────────────┐   4 spurs   ┌─────────┐
 │ KRONOS │────────────────▶│ MAYAK  │─────────────▶│ BIFROST ×4   │────────────▶│  UNITS  │
 │        │  network clock  │ store  │  point-to-   │ an ARGUS     │             │  Quake  │
 │ the    │                 │ uplink │  point       │ behind a port│             │  Gauss  │
 │ second │                 │        │              │ 1 up + 4 down│             │  Tesla… │
 └────────┘                 └───┬────┘              └──────────────┘             └─────────┘
      ▲                         │
   POLARIS or SPUTNIK           ▼  LP I²C        BIFROST and ARGUS are ONE BOARD, one firmware — a
   (the GNSS receiver)       HERMES ──▶ BMS · MPPT · battery · panel
                                                  card pressed on Kronos's time bus ribbon is a Bifrost

   Every cable that leaves the enclosure crosses a GALVANI board — isolation, protection and
   the spur's feed. Inside the enclosure a unit's link is a plain CABLE and no 485; Kronos's time
   bus to the cards is M-LVDS (kronos/HARDWARE.md).
```

Stránky jsou psané pro zkušené stavitele: dávají topologii a zdůvodnění, ne návod.

## Víte to?

Nic z toho ještě není postavené, takže odpověď může návrh změnit. Stačí jedna věta, i „nemá to
cenu“. GitHub chce účet, e-mail ne.

- **Máte venku elektroniku pět let a déle?** Co odešlo jako první?
  → [odpovědět na GitHubu](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20M%C3%A1te%20venku%20elektroniku%20p%C4%9Bt%20let%20a%20d%C3%A9le%3F&body=M%C3%A1te%20venku%20elektroniku%20p%C4%9Bt%20let%20a%20d%C3%A9le%3F%20Co%20ode%C5%A1lo%20jako%20prvn%C3%AD%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20) · [e-mailem](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20M%C3%A1te%20venku%20elektroniku%20p%C4%9Bt%20let%20a%20d%C3%A9le%3F&body=M%C3%A1te%20venku%20elektroniku%20p%C4%9Bt%20let%20a%20d%C3%A9le%3F%20Co%20ode%C5%A1lo%20jako%20prvn%C3%AD%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20)
- **Měříte otřesy země?** Trubka ve vyvrtané díře 40 cm hluboko, nebo přístroj na bloku betonu: co
  dobrovolník doma opravdu osadí?
  → [odpovědět na GitHubu](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20M%C4%9B%C5%99%C3%ADte%20ot%C5%99esy%20zem%C4%9B%3F&body=M%C4%9B%C5%99%C3%ADte%20ot%C5%99esy%20zem%C4%9B%3F%20Trubka%20ve%20vyvrtan%C3%A9%20d%C3%AD%C5%99e%2040%20cm%20hluboko%2C%20nebo%20p%C5%99%C3%ADstroj%20na%20bloku%20betonu%3A%20co%20dobrovoln%C3%ADk%20doma%20opravdu%20osad%C3%AD%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20) · [e-mailem](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20M%C4%9B%C5%99%C3%ADte%20ot%C5%99esy%20zem%C4%9B%3F&body=M%C4%9B%C5%99%C3%ADte%20ot%C5%99esy%20zem%C4%9B%3F%20Trubka%20ve%20vyvrtan%C3%A9%20d%C3%AD%C5%99e%2040%20cm%20hluboko%2C%20nebo%20p%C5%99%C3%ADstroj%20na%20bloku%20betonu%3A%20co%20dobrovoln%C3%ADk%20doma%20opravdu%20osad%C3%AD%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20)
- **Hlídáte mráz v sadu?** Stačí teplota v 5 cm a ve 2 m každých deset minut, nebo je potřeba i
  vítr a rosný bod?
  → [odpovědět na GitHubu](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20Hl%C3%ADd%C3%A1te%20mr%C3%A1z%20v%20sadu%3F&body=Hl%C3%ADd%C3%A1te%20mr%C3%A1z%20v%20sadu%3F%20Sta%C4%8D%C3%AD%20teplota%20v%205%20cm%20a%20ve%202%20m%20ka%C5%BEd%C3%BDch%20deset%20minut%2C%20nebo%20je%20pot%C5%99eba%20i%20v%C3%ADtr%20a%20rosn%C3%BD%20bod%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20) · [e-mailem](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20Hl%C3%ADd%C3%A1te%20mr%C3%A1z%20v%20sadu%3F&body=Hl%C3%ADd%C3%A1te%20mr%C3%A1z%20v%20sadu%3F%20Sta%C4%8D%C3%AD%20teplota%20v%205%20cm%20a%20ve%202%20m%20ka%C5%BEd%C3%BDch%20deset%20minut%2C%20nebo%20je%20pot%C5%99eba%20i%20v%C3%ADtr%20a%20rosn%C3%BD%20bod%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20)

<details>
<summary><b>Další otázky</b></summary>

- **Máte venku krabici s elektronikou?** Co opravdu pomáhá proti rosení uvnitř?
  → [odpovědět na GitHubu](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20M%C3%A1te%20venku%20krabici%20s%20elektronikou%3F&body=M%C3%A1te%20venku%20krabici%20s%20elektronikou%3F%20Co%20opravdu%20pom%C3%A1h%C3%A1%20proti%20rosen%C3%AD%20uvnit%C5%99%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20) · [e-mailem](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20M%C3%A1te%20venku%20krabici%20s%20elektronikou%3F&body=M%C3%A1te%20venku%20krabici%20s%20elektronikou%3F%20Co%20opravdu%20pom%C3%A1h%C3%A1%20proti%20rosen%C3%AD%20uvnit%C5%99%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20)
- **Napájíte venku něco malým solárním panelem?** Co v zimě selže první: baterie v mrazu, sníh na
  panelu, nebo něco jiného?
  → [odpovědět na GitHubu](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20Nap%C3%A1j%C3%ADte%20venku%20n%C4%9Bco%20mal%C3%BDm%20sol%C3%A1rn%C3%ADm%20panelem%3F&body=Nap%C3%A1j%C3%ADte%20venku%20n%C4%9Bco%20mal%C3%BDm%20sol%C3%A1rn%C3%ADm%20panelem%3F%20Co%20v%20zim%C4%9B%20sel%C5%BEe%20prvn%C3%AD%3A%20baterie%20v%20mrazu%2C%20sn%C3%ADh%20na%20panelu%2C%20nebo%20n%C4%9Bco%20jin%C3%A9ho%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20) · [e-mailem](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20Nap%C3%A1j%C3%ADte%20venku%20n%C4%9Bco%20mal%C3%BDm%20sol%C3%A1rn%C3%ADm%20panelem%3F&body=Nap%C3%A1j%C3%ADte%20venku%20n%C4%9Bco%20mal%C3%BDm%20sol%C3%A1rn%C3%ADm%20panelem%3F%20Co%20v%20zim%C4%9B%20sel%C5%BEe%20prvn%C3%AD%3A%20baterie%20v%20mrazu%2C%20sn%C3%ADh%20na%20panelu%2C%20nebo%20n%C4%9Bco%20jin%C3%A9ho%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20)
- **Vede vám venku dlouhý kabel?** Co přežilo blesk poblíž a co ne?
  → [odpovědět na GitHubu](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20Vede%20v%C3%A1m%20venku%20dlouh%C3%BD%20kabel%3F&body=Vede%20v%C3%A1m%20venku%20dlouh%C3%BD%20kabel%3F%20Co%20p%C5%99e%C5%BEilo%20blesk%20pobl%C3%AD%C5%BE%20a%20co%20ne%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20) · [e-mailem](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20Vede%20v%C3%A1m%20venku%20dlouh%C3%BD%20kabel%3F&body=Vede%20v%C3%A1m%20venku%20dlouh%C3%BD%20kabel%3F%20Co%20p%C5%99e%C5%BEilo%20blesk%20pobl%C3%AD%C5%BE%20a%20co%20ne%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20)
- **Měříte roky vlhkost půdy?** Na co čidlo v zemi nakonec umřelo?
  → [odpovědět na GitHubu](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20M%C4%9B%C5%99%C3%ADte%20roky%20vlhkost%20p%C5%AFdy%3F&body=M%C4%9B%C5%99%C3%ADte%20roky%20vlhkost%20p%C5%AFdy%3F%20Na%20co%20%C4%8Didlo%20v%20zemi%20nakonec%20um%C5%99elo%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20) · [e-mailem](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20M%C4%9B%C5%99%C3%ADte%20roky%20vlhkost%20p%C5%AFdy%3F&body=M%C4%9B%C5%99%C3%ADte%20roky%20vlhkost%20p%C5%AFdy%3F%20Na%20co%20%C4%8Didlo%20v%20zemi%20nakonec%20um%C5%99elo%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20)
- **Používáte data z cizích měřicích stanic?** Co musí stanice splnit, abyste jí věřili?
  → [odpovědět na GitHubu](https://github.com/Project-NIC/NIC-Heimdall/issues/new?title=NIC-Heimdall%3A%20Pou%C5%BE%C3%ADv%C3%A1te%20data%20z%20ciz%C3%ADch%20m%C4%9B%C5%99ic%C3%ADch%20stanic%3F&body=Pou%C5%BE%C3%ADv%C3%A1te%20data%20z%20ciz%C3%ADch%20m%C4%9B%C5%99ic%C3%ADch%20stanic%3F%20Co%20mus%C3%AD%20stanice%20splnit%2C%20abyste%20j%C3%AD%20v%C4%9B%C5%99ili%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20) · [e-mailem](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Heimdall%3A%20Pou%C5%BE%C3%ADv%C3%A1te%20data%20z%20ciz%C3%ADch%20m%C4%9B%C5%99ic%C3%ADch%20stanic%3F&body=Pou%C5%BE%C3%ADv%C3%A1te%20data%20z%20ciz%C3%ADch%20m%C4%9B%C5%99ic%C3%ADch%20stanic%3F%20Co%20mus%C3%AD%20stanice%20splnit%2C%20abyste%20j%C3%AD%20v%C4%9B%C5%99ili%3F%0A%0AOdpov%C4%9B%C4%8F%3A%20)

</details>

## Části

### Centrála a co na ní visí

| | | MCU |
|---|---|---|
| **[Mayak](mayak/)** | centrála — datalogger, uplink (modem · Wi-Fi · BLE k Handsetu), čtyři kmenová spojení, na kterých visí každá karta; žádné vlastní sběrnicové porty | ESP32-S31 |
| **[Kronos](kronos/)** | strážce času — TCXO disciplinovaný na GNSS, síťové hodiny na 2²² Hz, PPS a sekunda ke každé kartě po jednom plochém kabelu M-LVDS | STM32H523 |
| **[Polaris](kronos/polaris/)** | GNSS frontend Kronosu, kupovaný — modul přijímače jen pro čas a aktivní anténa na nosné desce s jedním konektorem a dvěma rezistory; žádný procesor. Osazuje se, když stanice nemá Sputnik | — |
| **[Bifrost](bifrost/)** · **[Argus](bifrost/argus/)** | **jedna karta, jeden firmware**: na plochém kabelu Kronosu je to Bifrost a formátuje odbočky NodBus s rámcem 40 B s absolutní sekundou; mimo něj je to Argus nesoucí čtyři segmenty mini s rámcem 16 B | STM32H523 |
| **[Hermes](hermes/)** | převodník BMS/MPPT — dotazuje akumulátor a panel na jakékoli sběrnici, se kterou přijdou (485 Modbus RTU, TTL, I²C, CAN), a centrále předává jeden blok registrů po I²C | STM32H523 |
| **[Galvani](galvani/)** | transportní vrstva — **jedenáct desek**, žádné varianty osazení: `G-I-N-025` (485, NodBus) · `G-I-M-005` (485, větev ModBus) · `G-O-10-10` (sklo 10 Mb/s, 10 km) · `G-O-2-100` (sklo 2 Mb/s, 1 m až 100 km) · `G-12-S` (izolovaných 12 V pro kupované zařízení) · `G-24-S` (spínaných 24 V na `PWR EXT` Palatine, pro zátěž, která není senzorem — čerpadlo) · `G-48-S` · `G-300-S` (napájecí buňky stanice) · `G-48-U` · `G-300-U-6` · `G-300-U-40` (strana jednotky, výstup 12 V). Každý kabel opouštějící skříň prochází jednou z nich | — |
| **[Daedalus](daedalus/)** | stanice jako konstrukce — stožár, základ, šachta, uzemnění, skříň, vedení kabelů; stavební průvodce | — |
| **[Gaia](gaia/)** | atlas umístění — kam na planetě stanice patří | — |
| **[Handset](mayak/handset/)** | aplikace pro uvádění do provozu — telefon u otevřené skříně, přes BLE | — |
| **[Mimir](mimir/)** (mini-Heimdall) | Mayak, Kronos, Bifrost, Argus, Palatine a Hermes na jedné DPS, každá sekce tak, jak ji kreslí její dokument, odbočky z plochého kabelu a křížené kabely jako spoje na desce; dva porty NodBus, čtyři segmenty mini, čtyři větve, záložní MasterNOD, Ethernet a USB | ESP32-S31 + 5× STM32H523 |
| **[Proteus](proteus/)** | Mayak, Kronos, Bifrost a Hermes na jedné malé DPS, zasunutý Polaris, modem LTE-M na záložním článku, jedna měděná trasa NodBus na desce, izolovaný modul DC/DC na vstupu, Ethernet a USB-C — celá centrála stanice v pozici 1-DIN | ESP32-S31 + 3× STM32H523 |
| **[Atlantis](atlantis/)** | vodní provedení — desky Galvani v tlakovém provedení a kabel zvolený pro prostředí; žádná vlastní jednotka. Úroveň 1 (Pascal a Gauss pár set metrů od břehu) se staví z rodiny Galvani; úroveň 2 (magnetometr 50–100 km od břehu na 300 V) je **odložena** | — |

### Jednotky — co měří a čím to měří

**Jednotky NodBus** (rámec 40 B, payload 32 B, za Bifrostem):

| | měří | senzorová část | MCU |
|---|---|---|---|
| **[Quake](quake/)** | pohyb půdy a lokální události, plus náklon; jedno ze dvou provedení pomalé magnetické pole, druhé i nejslabší místní otřesy | v obou dva MEMS: tichý `ADXL355` a `SCH16T-K01` s rozsahem ±8 g a gyroskopem. **Proužek** — úzká deska v trubce ve vyvrtané díře, za ní volitelně `RM3100` na vlastní destičce. **Deska** — tři geofony a převodník `ADS127L14`, na klidné místo | STM32H523 |
| **[Tesla](tesla/)** | VLF sferiky — blesky, rychlé pole B, časování TGF; tatáž deska je Pip a Steinmetz s vlastním programem | **tři feritové tyče** po 120° na komolém kuželu, diferenciální transimpedanční vstup, 24bitový převodník ΔΣ s 1,4 milionu vzorků za sekundu na tyč (`ADS127L18`, dva kanály na tyč) a modul s Linuxem, který signál zpracuje | STM32H523 + `RK3506J` |
| **[Pip](tesla/pip/)** | oblast D — úrovně nosných VLF/LF (SID) a dlouhovlnný čas pro stanici bez GNSS | **deska Tesly s vlastním programem**; typ NodBus 12. Pozdržen kvůli pokrytí vysílači, dokončen jako popis | STM32H523 + `RK3506J` |
| **[Steinmetz](tesla/steinmetz/)** | poruchy na elektrických vedeních — oblouk, koróna, částečné výboje — z vozidla při 80–100 km/h nebo z pevného místa | **deska Tesly s vlastním programem**; typ NodBus 13. Ve vozidle visí na Proteu v kabině přes jeden hybridní kabel | STM32H523 + `RK3506J` |
| **[Jansky](jansky/)** | celé dlouhovlnné pásmo 5–512 kHz najednou — blesky, oblouky na elektrických vedeních, až 1024 nosných, časové kódy, veřejné zprávy o počasí a výstrahy | **deska Tesly s výkonnějším linuxovým modulem**, který v jedné jednotce dělá to, co Tesla, Pip a Steinmetz po jednom | STM32H523 + `AM6254` |
| **[Marconi](marconi/)** | oblasti E a F — celé krátkovlnné pásmo 0,5–30 MHz najednou: až 1024 stanic, sondovací vysílače, únik, směr, celé spektrum jednou za sekundu | dvě zkřížené smyčky z měděné trubky do přímého vzorkování, `AD9251` na 2²⁶ pro každou smyčku, a modul s Linuxem | STM32H523 + `RK3576J` |
| **[Sputnik](sputnik/)** | integrální ionosféra — celkový obsah elektronů (TEC); a čas stanice, je-li osazen | vícepásmový přijímač GNSS `UM980`; pět slotů uzlů na jedné desce | STM32H523 |
| **[Palatine](palatine/)** | meteorologický základ — teplota/vlhkost vzduchu ve 2 m a 5 cm nad trávou, tlak, vítr, sluneční záření, UV, výška sněhu, srážky, vlhkost a teplota půdy, ovlhčení listů; a **[Chinook](palatine/chinook/)**, z čeho se skládá vzduch — kupované jednotky na týchž větvích | **žádný vlastní senzor** — čtyři izolované větve ModBus, kupované sondy RS-485 specifikované tím, co musí splnit, a vlastní MODy níže | STM32H523 |
| **[Photon](quark/scintillation/photon/)** | γ / rentgenové záření — počet, součet energií, největší událost, dvanáct energetických pásem, v každém rámci, akumulováno za sekundu | deska `Quark-Photon`: krychle CsI(Tl) + SiPM a PIN dioda jako jedno měření přepínané podle energie, a modul s Linuxem | STM32H523 + `RK3506J` |
| **[Positron](quark/scintillation/positron/)** | beta, obou znamének — a dva neutronové počty z téže krabice | deska `Quark-Neutron/Positron`: blok plastového scintilátoru 25 mm + SiPM; stínítka `⁶LiF/ZnS(Ag)` od [`Neutron`](quark/scintillation/neutron/) čtená fotonásobičem jako jeho první kanál — je pro něj rezervován typ 10; tentýž modul | STM32H523 + `RK3506J` |
| **[Argus](bifrost/argus/)** | nic — nese čtyři segmenty mini a skládá jejich záznamy 8 B do svého vlastního | karta (výše) | STM32H523 |

**Jednotky NodBus mini** (rámec 16 B, payload 8 B, za Argusem):

| | měří | senzorová část | MCU |
|---|---|---|---|
| **[Gauss](gauss/)** | pomalé geomagnetické pole — samostatná podoba, když stanice nemá Quake nebo má Quake bez magnetometru | `RM3100` v utěsněné trubce, v mořském provedení plněné olejem, trubka rodiny Barrel | STM32H523 |
| **[Quark-Tubes](quark/tubes/)** | záření pomocí trubic — každý kanál trubice se počítá na jedné desce, jen počty | deska `Quark-Tubes`: počítací H523; hlavice s trubicemi (GM trubice Photonu za odstupňovaným olovem, trubice He³/BF₃ Helionu, záchyt na Gd + GM trubice **Gadolinu** s **Rhodionem**, aktivace Rh) nemají MCU a dodávají jí impulzy | STM32H523 |
| **[Pascal](pascal/)** | vodní sloupec nad ním — měřič tsunami na mořském dně | piezorezistivní hloubkoměr na 30 bar, vsazený do stěny trubky plněné olejem | STM32H523 |

**Vlastní MODy ModBus** (na větvi Palatine, napájené izolovanými 12 V větve, s vlastním vstupem
`THVD1450`):

| | měří | senzorová část | MCU |
|---|---|---|---|
| **[Pluvius](pluvius/)** | srážky, vážením — gramy přitékající a gramy vypuštěné | záchytná plocha 200 cm² do nádoby na **tenzometrickém snímači 30 kg**, `ADS1235`, počítané peristaltické vypouštění 24 V na spínaném konektoru `EXT` Palatine | STM32H523 |
| **[Ceres](ceres/)** | objemový obsah vody v půdě a teplota půdy v její hloubce, jedna jednotka na hloubku v *patroně* | hřeben měřící přes borosilikátové sklo, deska zalitá v borosilikátové misce — postavena, protože žádný kupovaný povlak nepřežije hlínu | STM32H523 |
| **[Sakura](ceres/sakura/)** | ovlhčení listů a teplota na destičce | deska Ceres v téže misce, zavěšená v korunách pod 45°, sklem k obloze | STM32H523 |
| **[Babel](babel/)** | jakýkoli senzor, který se neprodává jako RS-485 Modbus — převedený přímo u senzoru, takže po stanici nikdy nejede cizí sběrnice | vstup I²C · SPI · UART · 1-Wire, výstup Modbus RTU; až čtyři pozice, každá odpovídá jako typ své veličiny | STM32H523 |

**Záření ve dvou provedeních:** **[Quark](quark/)** je radiační část, která měří tytéž veličiny
dvěma způsoby — **[Quark-Tubes](quark/tubes/)**, vysoké napětí, každá trubice počítaná na jedné
desce (GM trubice Photonu, **[Helion](quark/tubes/helion/)** a **[Gadolin](quark/tubes/gadolin/)**
jsou na ní hlavice s trubicemi, ne samostatné jednotky), a
**[Quark-Scintillation](quark/scintillation/)**, nízké napětí — Photon, Positron a jeho kanál
`Neutron`.

### Njord — vzdušná část

**Midgard je stanice na kabelech a skle; Njord je její vzdušná část** — pomalé jednotky tam, kam
kabel nedosáhne, na vlastním panelu a článku, přes LoRa na 868 MHz, vzorek každých deset minut, pro
Iris, pro Huginna nebo přes síť LoRaWAN ([`njord/`](njord/README.md)).

| | co to je | MCU |
|---|---|---|
| **[Iris](njord/iris/)** | přijímač ve stanici — na větvi Palatine, ModBus typ 8, každá polní jednotka jako multičidlo za její adresou | nRF54LM20A; dvě rádia, Wi-Fi, Ethernet |
| **[Arke](njord/arke/)** | velká polní jednotka — dvě vlastní větve ModBus: kupovaná čidla, Ceres, Sakura; vlastní 12V pack a GNSS | nRF54LM20A |
| **[Ratatoskr](njord/ratatoskr/)** | malá polní jednotka — teplota a vlhkost ve 2 m a v 5 cm, tlak, srážky tam, kde je Imber; jeden článek, malý skleněný panel | nRF54LM20A |
| **[Huginn](njord/huginn/)** | deska Iris v obyčejné krabičce tam, kde žádná stanice nestojí — po Ethernetu nebo Wi-Fi na kterýkoli server | jako Iris |

### Co se kupuje

**Pravidlo: hotová jednotka stojí o pár dolarů víc než holý senzor uvnitř ní a snímací prvek je za
každou cenu tatáž součástka — takže nic, co se dá koupit, se nestaví.** Vlastní desky stanice jsou
ty, které trh neprodává v podobě, která vydrží: centrála, hodiny, karta, rodina Galvani, jednotky
výše. Všechno ostatní je nákup a je specifikováno tím, co musí splnit; kde dokument jmenuje typ, je
to doporučení, od kterého může stavitel začít, nikdy požadavek. Co se kupuje a co musí každá věc
splnit: [`PARTS.md`](PARTS.md).

## Jak to funguje

**Čas pochází z jednoho místa.** Kronos disciplinuje síťové hodiny na GNSS a každý uzel počítá
*ty*, nikdy svůj vlastní krystal. Vzdálené jednotky visí za kartou na odbočkách bod–bod, každá
odbočka je vlastní časovou doménou s měřením zpoždění (ranging); dodaná přesnost je **±1 µs** v celé
stanici.

**Tři sběrnice.** NodBus nese plnohodnotné jednotky za kartou Bifrost, rámce 40 B v taktovaných
slotech TDMA; NodBus mini malé taktované jednotky za Argusem, rámce 16 B; ModBus každý kupovaný
senzor a vlastní MODy, dotazované na čtyřech izolovaných větvích Palatine. Adresa jednotky je její
identita, jeden bajt, nikdy se nepřekládá.

**Napájení.** Bateriový rozvod je 12 V stanice; napájená trasa opouští skříň na 48 V, nebo na 300 V
tam, kde 48 V neunese zátěž tak daleko, a deska na vzdáleném konci je převádí zpět na 12 V. Měď do
500 m, dál sklo.

Sběrnice, adresy a napájení celé: [`PRINCIPLE.md`](PRINCIPLE.md); jádro uzlu:
[`core/`](core/README.md).

## Proč na tom záleží

- **Seismika** — lokální pohyb půdy a detekce událostí; hustá síť je základem výstrah typu
  včasného varování před zemětřesením.
- **Ionosférický TEC** — vícefrekvenční GNSS měří celkový obsah elektronů přímo: kosmické počasí,
  šíření KV, korekce určování polohy a přechodové jevy, které otřásají horní atmosférou.
- **Záření a blesky** — levné relativní monitory: statistika mnoha uzlů, ne jeden přesný přístroj.
- **Vzájemná vazba** — velká seismická událost vyšle o minuty později akusticko-gravitační vlny
  nahoru do ionosféry; Quake a Sputnik v jedné lokalitě zachytí oba konce.
- **Přístrojem je hustota.** Satelity se pohybují a vzduch se pohybuje, takže síť vzorkuje
  vyvíjející se **4D objem**, nikoli soubor statických bodů — rozestup v mezoměřítku už rozliší to,
  co řídká síť nedokáže.

## Proč je propracovaný uzel ten úsporný

Lákavá „jednoduchá“ stanice posílá svůj surový signál ven a přemýšlení nechá na serveru. Je to
falešná úspora na tom jediném rozpočtu, který svazuje bezobslužný solární uzel: **energii.** DSP na
okraji stojí pár miliampér na malém procesoru a watt nebo dva tam, kde se počítá celé pásmo; totéž
pásmo posílané surově je sto megabitů za sekundu i víc a drží celý den zaměstnané **rádio**, a rádio
je žrout. **Takže složitý uzel je ten s nízkou spotřebou** — a spotřeba není číslo o výdrži baterie,
je to cena stanice, protože spotřeba lineárně škáluje solár i úložiště.

Stejná doktrína platí pro data: **ukládej změnu, ne surová data** · **detekce, ne metrologie** —
vědět, *že* se něco stalo, je jeden práh, absolutní tok je místo, kde se náklady násobí.
**Přístrojem je síť.** A protože okraj už vyrábí hotový produkt za každou stanici, připojení k
existujícímu agregátoru je na jeho straně triviální vložení, ne nová pipeline.

## Kolik to stojí

> **Odhad od oka, záměrně.** Řádová čísla, která mají ukázat *poměr*. Náklady na stanici se liší
> ±2×; pointa přežije chybové úsečky s velkou rezervou.

**Jeden hrubý model, jen součástky, a každé další číslo v projektu se čte proti němu:**

| co | zhruba |
|---|---|
| základ — Mayak, Kronos, karta, Palatine, Hermes; akumulátor 8 kWh a panel 690 W; skříň, šachta, stožár a uzemnění; kupovaná meteorologická sada | **~$3–4 k**, polovina z toho akumulátor, panel a konstrukce |
| jednotka s linuxovým modulem — Tesla, Jansky, Marconi, deska Quark-Scintillation — se svým párem Galvani a kabelem | **~$0,5–0,8 k** za kus |
| jednotka H523 — Quake, Gauss, Pascal, Pluvius — se svým párem Galvani a kabelem | **~$0,2–0,5 k** za kus |
| **plná stanice**, základ a pět nebo šest jednotek | **~$6–9 k** |

| rozsah | stanic | rozestup | @ ~$4 k (základ) … ~$8 k (plná) | = světových vojenských výdajů |
|---|---|---|---|---|
| jedna země (ČR) | 100 | ~28 km | ~$0,4–0,8 M | **~5–10 sekund** |
| koridor Baltské moře–Jadran | 1 000 | ~28 km | ~$4–8 M | ~1–1,5 minuty |
| **celá Eurasie** | 65 535 | ~29 km | **~$0,26–0,52 B** | **~0,8–1,7 hodiny** |
| celá planeta, mezoměřítko | ~178 000 | ~29 km | ~$0,7–1,4 B celkem | ~2,3–4,6 hodiny |

Ten řádek pro Eurasii není překlep: 65 535 stanic s rozestupem v mezoměřítku pokryje
v podstatě celou pevninu a pošle atmosférou naráz **~2,7 milionu současných paprsků**.
Celoplanetární civilní geofyzikální přístroj je **jeden velký infrastrukturní projekt** — linka
metra, dlouhý most — ne let na Měsíc. *(Světové vojenské výdaje ≈ $2,7 T/rok, veřejná čísla SIPRI.
Měřítko, ne politický postoj.)*

**Nejde o peníze a nejde o fyziku.** V kontinentálním měřítku je svazujícím omezením **přeshraniční
koordinace**. NIC je navržen tak, aby rostl zdola: každá stanice je autonomní, síť se skládá kousek
po kousku a k tomu, abyste začali se stovkou stanic v jedné zemi, nepotřebujete svolení celého
kontinentu.

## Kde co najít

Stránky jsou anglicky.

| stránka | co |
|---|---|
| **Začni tady** | |
| [`STATUS.md`](STATUS.md) | co je uzavřené, co otevřené, co řekne až postavená deska |
| [`REQUIREMENTS.md`](REQUIREMENTS.md) | co musí stanice umět, v rozsazích |
| [`PRINCIPLE.md`](PRINCIPLE.md) | jak stanice funguje: čas, sběrnice, adresy, kdo je NOD a kdo MOD, napájení |
| [`PARTS.md`](PARTS.md) | co stanice staví, co kupuje a co musí každá věc splnit; procesory a teploměry |
| [`NAMES.md`](NAMES.md) | jména a odkud pocházejí |
| **Stanice** | |
| [`core/`](core/README.md) | jádro uzlu: sběrnice, rámec, hodiny |
| [`core/COMMS.md`](core/COMMS.md) | co mluví s čím a po čem: každý spoj v jedné tabulce |
| [`core/INTEROP.md`](core/INTEROP.md) | kdo přebírá data a v jakém formátu |
| [`core/archive/`](core/archive/MLF.md) | archiv: MLF, kontejner, a NRC, kodek |
| [`core/archive/EXPORTERS.md`](core/archive/EXPORTERS.md) | exportéry: každý formát, který svět přijímá, zapsaný z archivu |
| **Stavba** | |
| [`daedalus/`](daedalus/README.md) | stanice jako stavba: stožár, ukotvení, šachta, uzemnění, skříň, vedení kabelů |
| [`gaia/`](gaia/README.md) | kam na planetě stanice patří |
| [`schematics/`](schematics/README.md) | výkresy, které přijdou, jedna složka na desku |
| **Pozadí** | |
| [`WHY.md`](WHY.md) | co se zvažovalo a odložilo, část po části |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | jak přichází změna a co pomůže nejvíc |

Složka každé části má svůj `README.md` a podle potřeby `HARDWARE.md`, `FIRMWARE.md`,
`CONSTRUCTION.md` a `WHY.md`. **Schéma zatím neexistuje — schématem je popis.** Koncept této
velikosti se vyvíjí v dokumentech, ne v EDA: `HARDWARE.md` každé desky nese její součástky, hodnoty,
piny a výpočty za nimi. Schémata patří ke kroku od konceptu ke stavbě a [`schematics/`](schematics/)
na ně čeká. Kdo nakreslí první desku, začíná z hotového popisu, ne z prázdné stránky — a jste-li to
vy, složka je vaše. Číslování v rámci celé stanice neexistuje; desku najdete pod jejím projektem
podle jména.

### Kód

**Přenositelná vrstva firmwaru je napsaná, vrstva u desek ne.** Firmware jednotky je popsán v jejím
`FIRMWARE.md` — start, stavy, sběrnice, čas, registry, poruchy. Co leží nad piny — bajty, proud
obrazu, datová cesta karty, archiv a **celá přenositelná vrstva hlavy**: příjem, odesílání na
server s okny a živým paketem, obě karty v kruhu, zrcadlo konfigurace, tunel ModBus, rámec hodnot
pro modem, strana GATT pro telefon, napájení a konzole — je přenositelné C, testované na počítači a
přeložené pro Cortex-M33 v H523 a RISC-V hlavy; co sahá na piny, časovače a DMA, se píše, jakmile se
`HARDWARE.md` desky ustálí: nejdřív deska, potom tato vrstva.

| | |
|---|---|
| jádro protokolu | [`core/proto/`](core/proto/) — rámce, adresy, CONTROL a roster; `LOAD`, proud a zkušební boot; datová cesta karty; příjem na hlavě, uplink, živý paket, obě karty, zrcadlo, tunel ModBus, rámec hodnot pro modem, strana GATT pro telefon, napájení a konzole — C99, `make check`, `make cross` |
| referenční knihovna archivu | [`core/archive/ref/`](core/archive/ref/) — MLF a NRC, pravidla záznamu a odesílání, odesílací sezení, v Pythonu a v C se stejnými bajty (`core/archive/ref/tests/test_c.py`), NRC změřený na otevřených nahrávkách |
| exportéry | [`core/archive/export/`](core/archive/export/) — lepidlo Heimdallu k miniSEED + StationXML a IAGA-2002 z NIC-SDK; CSV a SQL; čtené z archivu dodatečně |
| výpočty za dokumenty | [`gaia/tools/`](gaia/tools/) mapy umístění · [`gauss/models/`](gauss/models/) model umístění v mělké vodě · [`tesla/design/`](tesla/design/) pracovní list tyče, výpočet jejího pole a limitace a šumové dno řetězce · [`njord/calc/`](njord/calc/) spotřeba a dosah Njordu · [`quark/tubes/calc/`](quark/tubes/calc/) pulz Geigerovy trubice na jejím tranzistoru · [`quark/scintillation/photon/calc/`](quark/scintillation/photon/calc/) nábojové stupně scintilátorů a jejich energetická stupnice |

### Strom

Každý projekt je složka a díl, který patří k jinému, sedí v jeho podsložce. Pravý sloupec je
sběrnice a typ.

```
NIC-Heimdall/
├── mayak/              Mayak — the head: datalogger and uplink           NodBus 1
│   └── handset/        Handset — the commissioning app, over BLE
├── kronos/             Kronos — the clock
│   └── polaris/        Polaris — Kronos's GNSS front, bought
├── hermes/             Hermes — the BMS/MPPT converter
├── bifrost/            Bifrost — the card, NodBus master                 NodBus 2
│   └── argus/          Argus — the same card, NodBus mini master         NodBus 3
├── galvani/            Galvani — the eleven transport boards
├── mimir/              Mimir — mini-Heimdall, the station on one board
├── proteus/            Proteus — the smallest whole station head
├── quake/              Quake — seismograph                               NodBus 5
├── tesla/              Tesla — lightning and sferics                     NodBus 7
│   ├── pip/            Pip — longwave carriers: SID and time             NodBus 12
│   └── steinmetz/      Steinmetz — line faults on power lines            NodBus 13
├── jansky/             Jansky — longwave, all of it at once              NodBus 14
├── marconi/            Marconi — shortwave: the ionosphere               NodBus 4
├── sputnik/            Sputnik — GNSS TEC, and the station's time        NodBus 8
├── palatine/           Palatine — the meteo base, ModBus master          NodBus 6
│   └── chinook/        Chinook — air quality, bought units
├── quark/              Quark — the radiation part
│   ├── tubes/          Quark-Tubes — high voltage                        mini 2
│   │   ├── helion/     Helion — He³ / BF₃ neutron head
│   │   └── gadolin/    Gadolin — Gd neutron head, with Rhodion
│   └── scintillation/  Quark-Scintillation — low voltage
│       ├── photon/     Photon — γ / X-ray                                NodBus 9
│       ├── positron/   Positron — beta                                   NodBus 11
│       └── neutron/    Neutron — the photomultiplier channel             type 10 reserved
├── gauss/              Gauss — the magnetometer sonde                    mini 1
├── pascal/             Pascal — the pressure sonde, tsunami              mini 3
├── pluvius/            Pluvius — the weighing rain gauge                 ModBus 5
├── ceres/              Ceres — soil moisture                             ModBus 6
│   └── sakura/         Sakura — leaf wetness                             ModBus 7
├── babel/              Babel — any sensor → Modbus                       ModBus 4 bare
├── njord/              Njord — the air part, LoRa at 868 MHz
│   ├── iris/           Iris — the receiver at the station                ModBus 8
│   ├── arke/           Arke — the large field unit, two ModBus arms
│   ├── ratatoskr/      Ratatoskr — the small field unit
│   └── huginn/         Huginn — the gateway to the internet
├── atlantis/           Atlantis — the water build
├── daedalus/           Daedalus — the station as a structure
├── gaia/               Gaia — the siting atlas
├── schematics/         the drawings to come, one folder a board
└── core/               the node core — bus, frame, clock, archive
```

## Co je otevřené

Co je uzavřené, co otevřené a co řekne až postavená deska, je v [`STATUS.md`](STATUS.md). Koncept
této velikosti bude obsahovat chyby a konzistence mezi stránkami není totéž co správnost: kdo
nějakou najde, ověří ji proti záznamu a opraví záznam ([`CONTRIBUTING.md`](CONTRIBUTING.md)).

Software pod licencí MIT, viz [LICENSE](LICENSE); návrh hardwaru, stránky a obrázky pod CERN-OHL-P
v2, viz [LICENSE-HW](LICENSE-HW).

## Poděkování

AI asistentovi Claude (Anthropic) za velkou pomoc s tímto projektem.

Vive la résistance ! ✊
