1. Nieudane uruchomienie pipeline (błąd htmlint):
https://github.com/mhorowska/breach-checker/actions/runs/48769124820

Błąd z logu:
```
L14 |        <h1>Breach Checker
        ^ Tag must be paired, missing: [ </h1> ], start tag match failed [ <h1> ] on line 14. (tag-pair)
```

Udane uruchomienie pipeline:
https://github.com/mhorowska/breach-checker/actions/runs/48773943684

Wyjaśnienie:

W poprzedniej wersji pipeline'u job `verify` pobierał z rejestru tylko obraz backendu (`docker compose pull backend`), podczas gdy obraz frontendu był budowany lokalnie przez `docker compose up`. Oznacza to, że weryfikacja sprawdzała faktycznie tylko jeden z dwóch obrazów, które trafiają na produkcję.

W obecnej wersji job `verify` pobiera oba obrazy z rejestru (`docker compose pull backend frontend`) używając dokładnie tych samych tagów SHA, które zostały opublikowane w jobach `build-and-push` i `build-frontend`. Dzięki temu test dymny uruchamia dokładnie te same obrazy, które trafią do użytkowników, weryfikując kompletny stack produkcyjny. Dodatkowo etap `htmlint` w Dockerfile frontendu działa jako gate quality - błąd w HTML zatrzymuje build przed publikacją do rejestru, więc wadliwy obraz nigdy nie trafi do weryfikacji ani produkcji.

2. Nieudane uruchomienie z pominiętym promote:
https://github.com/mhorowska/breach-checker/actions/runs/XXXXX

Udane uruchomienie z promote:
https://github.com/mhorowska/breach-checker/actions/runs/YYYYY

Wyjaśnienie:

Po nieudanym uruchomieniu tag `latest` backendu wskazywał na obraz z poprzedniego, zielonego commita (jeśli taki istniał) lub w ogóle nie istniał, podczas gdy tag SHA nowo zbudowanego (ale niesprawdzonego) obrazu już był opublikowany w rejestrze. Dla kogoś, kto pobiera obraz bez podawania tagu (czyli domyślnie `latest`), oznacza to, że otrzymuje starszą, sprawdzoną wersję zamiast najnowszego, potencjalnie wadliwego buildu. W nowej wersji pipeline'u tag `latest` jest nadawany dopiero przez job `promote` po przejściu weryfikacji, dzięki czemu zawsze wskazuje na ostatni zweryfikowany obraz i użytkownicy nie otrzymają przypadkiem niesprawdzonej wersji.
