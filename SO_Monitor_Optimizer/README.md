# SO Monitor & Optimizer
Lucru individual – Sisteme de Operare

## Pornire pe Windows, in terminalul VS Code (PowerShell)
```
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```
Teste: `.\.venv\Scripts\python.exe -m unittest -v`

## Module
- Dashboard: CPU, RAM, disc, istoric 60 secunde, export CSV, avertizare vizuala peste 80%.
- Processes: PID, nume, CPU, RAM RSS; CPU per proces poate depasi 100% pe mai multe nuclee; prima masuratoare este de incalzire.
- CPU Scheduler: FCFS, SJF, SRTF, Round Robin, Priority (nepreemptiv, numar mai mic = prioritate mai mare). Simulare mono-CPU, fara cost de comutare. Timp rotatie = final - sosire; asteptare = rotatie - durata; raspuns = prima executie - sosire.
- Memory Allocation: First Fit, Next Fit, Best Fit, Worst Fit. Blocuri libere distincte; fara eliberari in aceasta simulare. Next Fit reia cautarea din restul blocului precedent. Fragmentare = 1 - bloc maxim / total liber; zero daca nu exista spatiu liber.
- Page Replacement: FIFO, LRU, NRU, Second Chance. NRU reseteaza R periodic; la egalitate alege pagina incarcata cel mai devreme (regula determinista). W marcheaza scriere. Cadrele din tabel reprezinta paginile rezidente, nu ordinea fizica a cadrelor.
- Reports: comparatii si export CSV per modul.

Monitorizarea este reala; algoritmii sunt simulari, nu modifica sistemul de operare. Datele monitorizarii sunt pastrate in memorie (maximum 3600 esantioane) pana la export. Nu necesita drepturi de administrator pentru operatiunile de baza. Unele procese protejate pot fi omise.

Verificare: patru teste unitare si test de pornire/executare a modulelor grafice in Linux cu afisaj virtual. Rularea pe Windows trebuie confirmata local.
