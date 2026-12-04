# Raport bezpieczeństwa obrazów

- **Data skanu:** 2026-12-04
- **Narzędzie:** Trivy `0.76.0` (`aquasec/trivy:0.76.0`)

| Obraz | Rozmiar | HIGH/CRITICAL (wszystkie) | HIGH/CRITICAL (z poprawką) |
| :--- | :--- | :--- | :--- |
| `breach-checker-frontend:przed` | 93.7 MB | 24 (HIGH: 23, CRITICAL: 1) | 24 (HIGH: 23, CRITICAL: 1) |
| `breach-checker-frontend:prod` | 102 MB | 13 (HIGH: 13, CRITICAL: 0) | 13 (HIGH: 13, CRITICAL: 0) |
| `breach-checker-backend:dev` | 227 MB | 54 (HIGH: 54, CRITICAL: 0) | 7 (HIGH: 7, CRITICAL: 0) |
| `breach-checker-backend:prod` | 211 MB | 54 (HIGH: 54, CRITICAL: 0) | 7 (HIGH: 7, CRITICAL: 0) |

## Decyzje bezpieczeństwa
W projekcie zastosowano wieloetapowe budowanie (multi-stage) dla frontendu, dzięki czemu narzędzia kontroli jakości (`node`, `npm`, `htmlhint`) nie trafiają do obrazu końcowego, oraz przebudowano obrazy z flagą `--pull` na najświeższych obrazach bazowych. Aktualizacja bazy `nginx:alpine` (z Alpine 3.24.3 do 3.24.4) usunęła 11 podatności, w tym jedyną krytyczną (`CRITICAL`), a w backendzie usunięcie narzędzi deweloperskich zmniejszyło rozmiar obrazu z 227 MB do 211 MB. Pozostałych 47 podatności bez dostępnej poprawki w obrazie `python:3.12-slim` (Debian 13.8) nie da się dziś naprawić aktualizacją pakietów, ponieważ pochodzą z obrazu bazowego i czekają na łatki dystrybucji (a 13 podatności w `nginx:alpine` i 7 w backendzie wymaga nowszych wydań obrazów bazowych lub aktualizacji pakietów systemowych). Ryzyko wykorzystania tych podatności ograniczono poprzez uruchomienie backendu bez uprawnień root (`appuser`) oraz utwardzenie kontenera w `docker-compose.yml`. Skanowanie będzie powtarzane cyklicznie (raz w tygodniu) oraz przed każdym wdrożeniem nowej wersji aplikacji.