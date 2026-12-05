import json
from IPython.display import HTML, JSON, display

from sentiment import nacti_slovnik_z_csv
from zpravy import stahni_zpravy
from csu import ziskej_indikator_duvery_csu_presne
from kurzy_cnb import nacti_kurzy_vsechny_meny_cnb


def vykresli_html_prehled(
    skore_zprav,
    detaily_clanku,
    index_duvery,
    obdobi_duvery,
    kurzy_dict,
    vychozi_mena="EUR",
    zakladni_skore=0.0,
    csv_slova_zdroj="https://raw.githubusercontent.com/JanPrichzi/Projek_Prehled_Python/main/slova.csv",
):
    def vytvor_payload(skore, clanky, idx_duvery, obd_duvery, kurzy):
        return {
            "skoreZprav": round(float(skore), 2),
            "zakladniSkore": round(float(zakladni_skore), 2),
            "clanky": clanky,
            "indexDuvery": idx_duvery,
            "obdobiDuvery": obd_duvery or "",
            "kurzy": kurzy,
            "vychoziMena": vychozi_mena if vychozi_mena in kurzy else (next(iter(kurzy), "EUR")),
        }

    # Callback funkce, kterou zavolá tlačítko "Znovu načíst data" z HTML v Google Colabu
    def _obnovit_data_colab_callback():
        novy_slovnik = nacti_slovnik_z_csv(csv_slova_zdroj, oddelovac=";")
        nove_skore, nove_detaily = stahni_zpravy(
            vrat_detaily=True,
            slovnik_podle_vahy=novy_slovnik,
            zakladni_skore=zakladni_skore,
        )
        novy_index, nove_obdobi = ziskej_indikator_duvery_csu_presne(vrat_obdobi=True)
        try:
            nove_kurzy = nacti_kurzy_vsechny_meny_cnb(okno_dni=90, neutralni_pasmo_pct=0.5)
        except Exception:
            nove_kurzy = {}

        return JSON(vytvor_payload(nove_skore, nove_detaily, novy_index, nove_obdobi, nove_kurzy))

    try:
        from google.colab import output
        output.register_callback("obnovit_data_6", _obnovit_data_colab_callback)
    except ImportError:
        pass

    data_payload = vytvor_payload(
        skore_zprav,
        detaily_clanku,
        index_duvery,
        obdobi_duvery,
        kurzy_dict,
    )
    json_data = json.dumps(data_payload, ensure_ascii=False)

    html_code = f"""
    <div id="app-root-6" style="font-family: Inter, system-ui, -apple-system, sans-serif; margin: 16px 0;">
      <style>
        .toolbar-6 {{
          display: flex;
          flex-wrap: wrap;
          align-items: center;
          gap: 10px;
        }}
        .btn-spustit {{
          background: linear-gradient(135deg, #1e293b, #0f172a);
          color: #ffffff;
          border: none;
          padding: 12px 20px;
          font-size: 15px;
          font-weight: 600;
          border-radius: 10px;
          cursor: pointer;
          box-shadow: 0 4px 12px rgba(15, 23, 42, 0.18);
          transition: transform 0.15s ease, box-shadow 0.15s ease, opacity 0.2s ease;
        }}
        .btn-spustit:hover:not(:disabled) {{
          transform: translateY(-1px);
          box-shadow: 0 6px 16px rgba(15, 23, 42, 0.25);
        }}
        .btn-spustit:active:not(:disabled) {{
          transform: translateY(0);
        }}
        .btn-spustit:disabled {{
          opacity: 0.65;
          cursor: wait;
        }}
        .btn-secondary-6 {{
          background: #ffffff;
          color: #0f172a;
          border: 1.5px solid #cbd5e1;
          box-shadow: 0 2px 6px rgba(15, 23, 42, 0.06);
        }}
        .btn-secondary-6:hover:not(:disabled) {{
          border-color: #0f172a;
          background: #f8fafc;
        }}
        .status-msg-6 {{
          font-size: 13px;
          font-weight: 600;
          color: #334155;
          margin-left: 4px;
        }}

        .dashboard-card {{
          display: none;
          margin-top: 14px;
          background: #ffffff;
          border: 2px solid #0f172a;
          border-radius: 16px;
          padding: 24px;
          box-shadow: 0 12px 30px rgba(15, 23, 42, 0.08);
          color: #000000;
        }}
        .dashboard-card.visible {{
          display: block;
          animation: fadeInCard 0.25s ease-out;
        }}
        @keyframes fadeInCard {{
          from {{ opacity: 0; transform: translateY(6px); }}
          to {{ opacity: 1; transform: translateY(0); }}
        }}

        .top-row {{
          display: flex;
          justify-content: center;
          align-items: stretch;
          gap: 20px;
          margin-bottom: 28px;
          transition: all 0.3s ease;
        }}
        .top-row.expanded {{
          justify-content: space-between;
        }}

        .score-box {{
          flex: 0 1 420px;
          background: #f8fafc;
          border: 1.5px solid #cbd5e1;
          border-radius: 14px;
          padding: 18px 22px;
          text-align: center;
          cursor: pointer;
          user-select: none;
          display: flex;
          flex-direction: column;
          justify-content: center;
          align-items: center;
          transition: all 0.3s ease;
        }}
        .score-box:hover {{
          border-color: #0f172a;
          background: #f1f5f9;
        }}
        .top-row.expanded .score-box {{
          flex: 0 0 320px;
        }}

        .box-title {{
          font-size: 32px;
          font-weight: 800;
          line-height: 1.2;
          letter-spacing: -0.01em;
          color: #000000;
          margin-bottom: 8px;
        }}
        .big-metric {{
          font-size: 32px;
          font-weight: 800;
          line-height: 1.2;
          color: #000000;
          margin: 4px 0;
        }}
        .period-label {{
          font-size: 15px;
          font-weight: 600;
          color: #334155;
          margin-top: 2px;
        }}
        .hint-text {{
          font-size: 12px;
          color: #475569;
          margin-top: 6px;
        }}

        .articles-panel {{
          display: none;
          flex: 1;
          background: #f8fafc;
          border: 1.5px solid #cbd5e1;
          border-radius: 14px;
          padding: 16px 20px;
          max-height: 310px;
          overflow-y: auto;
        }}
        .top-row.expanded .articles-panel {{
          display: block;
        }}
        .articles-header-row {{
          display: flex;
          justify-content: space-between;
          align-items: center;
          gap: 12px;
          margin-bottom: 10px;
        }}
        .articles-header-title {{
          font-size: 18px;
          font-weight: 800;
          color: #000000;
          margin-bottom: 0;
        }}
        .article-item {{
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          gap: 12px;
          padding: 8px 0;
          border-bottom: 1px solid #e2e8f0;
          font-size: 13.5px;
          color: #000000;
        }}
        .article-score {{
          white-space: nowrap;
          font-weight: 700;
          background: #e2e8f0;
          color: #000000;
          padding: 2px 8px;
          border-radius: 999px;
          font-size: 12px;
        }}
        .articles-source-row {{
          margin-top: 12px;
          padding-top: 10px;
          border-top: 1px solid #cbd5e1;
          font-size: 12px;
        }}

        .bottom-row {{
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 24px;
          align-items: stretch;
        }}
        @media (max-width: 780px) {{
          .bottom-row {{
            grid-template-columns: 1fr;
          }}
          .top-row.expanded {{
            flex-direction: column;
          }}
          .top-row.expanded .score-box {{
            flex: 1 1 auto;
          }}
        }}

        .info-panel {{
          background: #f8fafc;
          border: 1.5px solid #e2e8f0;
          border-radius: 14px;
          padding: 20px;
          display: flex;
          flex-direction: column;
          justify-content: space-between;
          height: 100%;
          box-sizing: border-box;
        }}
        .info-panel.center-text {{
          text-align: center;
        }}
        .comment-text {{
          margin-top: 8px;
          font-size: 15px;
          font-weight: 600;
          color: #0f172a;
        }}
        .source-note {{
          margin-top: 12px;
          padding-top: 8px;
          border-top: 1px solid #e2e8f0;
          font-size: 11.5px;
          color: #475569;
          word-break: break-all;
        }}
        .source-note a,
        .articles-source-row a {{
          color: #1d4ed8;
          text-decoration: underline;
          cursor: pointer;
        }}

        .currency-header {{
          display: flex;
          flex-wrap: wrap;
          align-items: center;
          justify-content: center;
          gap: 8px;
          margin-bottom: 12px;
        }}
        .currency-select {{
          padding: 6px 10px;
          font-size: 18px;
          font-weight: 700;
          border-radius: 8px;
          border: 1.5px solid #000000;
          background: #ffffff;
          color: #000000;
          cursor: pointer;
        }}
        .kurz-grid {{
          display: grid;
          grid-template-columns: auto auto;
          justify-content: center;
          column-gap: 18px;
          row-gap: 8px;
          font-size: 15px;
          margin-top: 10px;
        }}
        .kurz-label {{
          font-weight: 700;
          text-align: left;
          color: #000000;
        }}
        .kurz-val {{
          font-weight: 600;
          text-align: left;
          color: #000000;
        }}
      </style>

      <div class="toolbar-6">
        <button id="btn-spustit-6" class="btn-spustit" onclick="spustitDashboard6()">
          ▶ Spustit přehled
        </button>
        <button id="btn-reload-6" class="btn-spustit btn-secondary-6 colab-only-btn" onclick="znovuNacistData6()">
          🔄 Znovu načíst data (API / RSS)
        </button>
        <button id="btn-download-6" class="btn-spustit btn-secondary-6 colab-only-btn" onclick="stahnoutStandaloneHtml6()">
          ⬇ Stáhnout HTML
        </button>
        <span id="colab-status-6" class="status-msg-6 colab-only-btn"></span>
      </div>

      <div id="dashboard-card-6" class="dashboard-card">
        <div id="top-row-6" class="top-row">
          <div id="score-box-6" class="score-box" onclick="prepniDetailyZprav6()" title="Kliknutím rozbalíte/sbalíte detail článků">
            <div class="box-title">SKÓRE ZPRÁV</div>
            <div id="score-value-6" class="big-metric">0</div>
            <div id="score-emoji-6" style="font-size: 24px;">😐</div>
            <div id="score-hint-6" class="hint-text">Kliknutím zobrazíte detail článků</div>
          </div>

          <div id="articles-panel-6" class="articles-panel">
            <div class="articles-header-row">
              <div class="articles-header-title">DETAILNÍ ROZEPSÁNÍ ČLÁNKŮ</div>
              <span id="base-score-6" class="article-score">Základní skóre: 0</span>
            </div>
            <div id="articles-list-6"></div>
            <div class="articles-source-row">
              Zdroj: <a href="https://ct24.ceskatelevize.cz" target="_blank" rel="noopener noreferrer">https://ct24.ceskatelevize.cz</a>
            </div>
          </div>
        </div>

        <div class="bottom-row">
          <div class="info-panel center-text">
            <div>
              <div class="box-title">SOUHRNNÝ INDIKÁTOR DŮVĚRY</div>
              <div id="csu-value-6" class="big-metric">–</div>
              <div id="csu-period-6" class="period-label"></div>
              <div id="csu-comment-6" class="comment-text">Načítání...</div>
            </div>
            <div class="source-note">
              Zdroj: <a href="https://csu.gov.cz/konjunkturalni-pruzkumy" target="_blank" rel="noopener noreferrer">https://csu.gov.cz/konjunkturalni-pruzkumy</a>
            </div>
          </div>

          <div class="info-panel center-text">
            <div>
              <div class="currency-header">
                <span class="box-title" style="margin: 0;">KURZ</span>
                <select id="currency-select-6" class="currency-select" onchange="aktualizujKurz6()"></select>
                <span class="box-title" style="margin: 0;">/CZK</span>
              </div>

              <div class="kurz-grid">
                <div class="kurz-label">Aktuální kurz:</div>
                <div id="kurz-aktualni-6" class="kurz-val">–</div>

                <div class="kurz-label">90denní průměr:</div>
                <div id="kurz-ma90-6" class="kurz-val">–</div>

                <div class="kurz-label">Odchylka:</div>
                <div id="kurz-odchylka-6" class="kurz-val">–</div>

                <div class="kurz-label">EXPORTÉR:</div>
                <div id="kurz-export-6" class="kurz-val">–</div>

                <div class="kurz-label">IMPORTÉR:</div>
                <div id="kurz-import-6" class="kurz-val">–</div>
              </div>
            </div>

            <div class="source-note">
              Zdroj: <a href="https://www.cnb.cz/cs/financni-trhy/devizovy-trh/kurzy-devizoveho-trhu/kurzy-devizoveho-trhu/" target="_blank" rel="noopener noreferrer">https://www.cnb.cz/cs/financni-trhy/devizovy-trh/kurzy-devizoveho-trhu/kurzy-devizoveho-trhu/</a>
            </div>
          </div>
        </div>
      </div>

      <script>
        let PAYLOAD_6 = {json_data};

        function formatCzNumber(num, decimals = 2) {{
          return Number(num).toLocaleString("cs-CZ", {{
            minimumFractionDigits: decimals,
            maximumFractionDigits: decimals
          }});
        }}

        function spustitDashboard6() {{
          const card = document.getElementById("dashboard-card-6");
          const btn = document.getElementById("btn-spustit-6");
          card.classList.add("visible");
          btn.textContent = "↻ Obnovit zobrazení přehledu";
          naplnData6();
        }}

        function prepniDetailyZprav6() {{
          const topRow = document.getElementById("top-row-6");
          const hint = document.getElementById("score-hint-6");
          topRow.classList.toggle("expanded");
          if (topRow.classList.contains("expanded")) {{
            hint.textContent = "Kliknutím skryjete detail článků";
          }} else {{
            hint.textContent = "Kliknutím zobrazíte detail článků";
          }}
        }}

        function komentarDuvery6(val) {{
          if (val === null || val === undefined || Number.isNaN(Number(val))) {{
            return "Data z ČSÚ nejsou aktuálně k dispozici.";
          }}
          const n = Number(val);
          if (n < 99) {{
            return "Ekonomická důvěra je podprůměrná.";
          }}
          if (n >= 99 && n < 100) {{
            return "Ekonomická důvěra je lehce podprůměrná.";
          }}
          if (n === 100) {{
            return "Ekonomická důvěra je na historickém průměru.";
          }}
          if (n > 100 && n <= 101) {{
            return "Ekonomická důvěra je lehce nadprůměrná.";
          }}
          return "Ekonomická důvěra je nadprůměrná.";
        }}

        function naplnData6() {{
          const s = PAYLOAD_6.skoreZprav;
          const scoreEl = document.getElementById("score-value-6");
          const emojiEl = document.getElementById("score-emoji-6");
          scoreEl.textContent = formatCzNumber(s, 2).replace(/,?00$/, "");

          if (s > 0) {{
            emojiEl.textContent = "😊";
          }} else if (s < 0) {{
            emojiEl.textContent = "😞";
          }} else {{
            emojiEl.textContent = "😐";
          }}

          const baseScoreFormatted = Number(PAYLOAD_6.zakladniSkore ?? 0).toLocaleString("cs-CZ", {{ maximumFractionDigits: 2 }});
          document.getElementById("base-score-6").textContent = `Základní skóre: ${{baseScoreFormatted}}`;

          const listEl = document.getElementById("articles-list-6");
          listEl.innerHTML = "";
          (PAYLOAD_6.clanky || []).forEach((cl) => {{
            const row = document.createElement("div");
            row.className = "article-item";
            const scFormatted = Number(cl.skore).toLocaleString("cs-CZ", {{ maximumFractionDigits: 2 }});
            row.innerHTML = `
              <div>${{cl.oznaceni}} ${{cl.titulek}}</div>
              <span class="article-score">Skóre: ${{scFormatted}}</span>
            `;
            listEl.appendChild(row);
          }});

          const csuVal = PAYLOAD_6.indexDuvery;
          const csuPeriod = PAYLOAD_6.obdobiDuvery;
          const csuPeriodEl = document.getElementById("csu-period-6");
          const csuEl = document.getElementById("csu-value-6");
          const csuCommentEl = document.getElementById("csu-comment-6");

          if (csuVal !== null && csuVal !== undefined) {{
            csuEl.textContent = `${{formatCzNumber(csuVal, 1)}} %`;
          }} else {{
            csuEl.textContent = "N/A";
          }}
          csuCommentEl.textContent = komentarDuvery6(csuVal);
          csuPeriodEl.textContent = csuPeriod ? `${{csuPeriod}}` : "";

          const selectEl = document.getElementById("currency-select-6");
          const aktualneVybrana = selectEl.value;
          const kody = Object.keys(PAYLOAD_6.kurzy || {{}}).sort();
          selectEl.innerHTML = "";
          if (kody.length > 0) {{
            const cilovaMena = (aktualneVybrana && PAYLOAD_6.kurzy[aktualneVybrana])
              ? aktualneVybrana
              : PAYLOAD_6.vychoziMena;
            kody.forEach((kod) => {{
              const opt = document.createElement("option");
              const m = PAYLOAD_6.kurzy[kod];
              opt.value = kod;
              opt.textContent = `${{kod}} – ${{m.nazev}}`;
              if (kod === cilovaMena) {{
                opt.selected = true;
              }}
              selectEl.appendChild(opt);
            }});
          }}
          aktualizujKurz6();
        }}

        function aktualizujKurz6() {{
          const selectEl = document.getElementById("currency-select-6");
          const kod = selectEl.value;
          const info = (PAYLOAD_6.kurzy || {{}})[kod];

          if (!info) {{
            document.getElementById("kurz-aktualni-6").textContent = "–";
            document.getElementById("kurz-ma90-6").textContent = "–";
            document.getElementById("kurz-odchylka-6").textContent = "–";
            document.getElementById("kurz-export-6").textContent = "–";
            document.getElementById("kurz-import-6").textContent = "–";
            return;
          }}

          document.getElementById("kurz-aktualni-6").textContent = `${{formatCzNumber(info.aktualni_kurz, 3)}} Kč (${{info.datum}})`;
          document.getElementById("kurz-ma90-6").textContent = `${{formatCzNumber(info.ma90, 3)}} Kč`;
          const sign = info.odchylka_pct > 0 ? "+" : "";
          document.getElementById("kurz-odchylka-6").textContent = `${{sign}}${{formatCzNumber(info.odchylka_pct, 2)}} %`;
          document.getElementById("kurz-export-6").textContent = info.export_stav;
          document.getElementById("kurz-import-6").textContent = info.import_stav;
        }}

        async function znovuNacistData6() {{
          const btnReload = document.getElementById("btn-reload-6");
          const statusEl = document.getElementById("colab-status-6");

          if (typeof google === "undefined" || !google.colab || !google.colab.kernel) {{
            statusEl.textContent = "⚠️ Obnova API funguje pouze v aktivním Google Colabu.";
            return;
          }}

          btnReload.disabled = true;
          btnReload.textContent = "⏳ Stahuji čerstvá data...";
          statusEl.textContent = "";

          try {{
            const result = await google.colab.kernel.invokeFunction("obnovit_data_6", [], {{}});
            let novyPayload = result && result.data && result.data["application/json"];
            if (typeof novyPayload === "string") {{
              novyPayload = JSON.parse(novyPayload);
            }}
            if (novyPayload) {{
              PAYLOAD_6 = novyPayload;
              spustitDashboard6();
              const cas = new Date().toLocaleTimeString("cs-CZ");
              statusEl.textContent = `✅ Aktualizováno v ${{cas}}`;
            }} else {{
              statusEl.textContent = "⚠️ Nepodařilo se přečíst odpověď z Pythonu.";
            }}
          }} catch (err) {{
            statusEl.textContent = "⚠️ Chyba spojení s Colabem – spusťte buňku znovu.";
            console.error(err);
          }} finally {{
            btnReload.disabled = false;
            btnReload.textContent = "🔄 Znovu načíst data (API / RSS)";
          }}
        }}

        function stahnoutStandaloneHtml6() {{
          const root = document.getElementById("app-root-6");
          const clone = root.cloneNode(true);

          // Odstraníme tlačítka a stavový text určený jen pro Colab
          clone.querySelectorAll(".colab-only-btn").forEach((el) => el.remove());

          // Odstraníme původní skript a nahradíme ho čistou verzí s aktuálními daty
          clone.querySelectorAll("script").forEach((el) => el.remove());

          // Uvedeme klon karty do čistého výchozího stavu
          const cardClone = clone.querySelector("#dashboard-card-6");
          if (cardClone) cardClone.classList.remove("visible");

          const topRowClone = clone.querySelector("#top-row-6");
          if (topRowClone) topRowClone.classList.remove("expanded");

          const btnClone = clone.querySelector("#btn-spustit-6");
          if (btnClone) btnClone.textContent = "▶ Spustit přehled";

          const hintClone = clone.querySelector("#score-hint-6");
          if (hintClone) hintClone.textContent = "Kliknutím zobrazíte detail článků";

          const selectClone = clone.querySelector("#currency-select-6");
          if (selectClone) selectClone.innerHTML = "";

          const standaloneScript = [
            "<script>",
            "const PAYLOAD_6 = " + JSON.stringify(PAYLOAD_6) + ";",
            formatCzNumber.toString(),
            spustitDashboard6.toString(),
            prepniDetailyZprav6.toString(),
            komentarDuvery6.toString(),
            naplnData6.toString(),
            aktualizujKurz6.toString(),
            "</" + "script>"
          ].join("\\n");

          const fullHtml = [
            "<!DOCTYPE html>",
            '<html lang="cs">',
            "<head>",
            '  <meta charset="UTF-8">',
            '  <meta name="viewport" content="width=device-width, initial-scale=1.0">',
            "  <title>Přehled nálady ve společnosti a kurzů ČNB</title>",
            "</head>",
            '<body style="background-color: #f1f5f9; margin: 0; padding: 24px; display: flex; justify-content: center;">',
            '  <div style="width: 100%; max-width: 1480px;">',
            "    " + clone.outerHTML,
            "    " + standaloneScript,
            "  </div>",
            "</body>",
            "</html>"
          ].join("\\n");

          const blob = new Blob([fullHtml], {{ type: "text/html;charset=utf-8" }});
          const url = URL.createObjectURL(blob);
          const a = document.createElement("a");
          a.href = url;
          a.download = "prehled_nalady_a_kurzu.html";
          document.body.appendChild(a);
          a.click();
          document.body.removeChild(a);
          URL.revokeObjectURL(url);
        }}
      </script>
    </div>
    """
    display(HTML(html_code))
