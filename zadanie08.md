1. Nieudane uruchomienie pipeline (błąd htmlint):
https://github.com/mhorowska/breach-checker/actions/runs/XXXXX

Błąd z logu:
```
index.html: line 11, col 9, Tag must be paired, missing: [ </h1> ], start tag match failed [ <h1> ] at line 11, col 9. (tag-pair)
```

2. Udane uruchomienie pipeline:
https://github.com/mhorowska/breach-checker/actions/runs/YYYYY

3. Wyjaśnienie:

W poprzedniej wersji pipeline'u job `verify` pobierał z rejestru tylko obraz backendu (`docker compose pull backend`), podczas gdy obraz frontendu był budowany lokalnie przez `docker compose up`. Oznacza to, że weryfikacja sprawdzała faktycznie tylko jeden z dwóch obrazów, które trafiają na produkcję.

W obecnej wersji job `verify` pobiera oba obrazy z rejestru (`docker compose pull backend frontend`) używając dokładnie tych samych tagów SHA, które zostały opublikowane w jobch `build-and-push` i `build-frontend`. Dzięki temu test dymny uruchamia dokładnie te same obrazy, które trafią do użytkowników, weryfikując kompletny stack produkcyjny. Dodatkowo etap `htmlint` w Dockerfile frontendu działa jako gate quality - błąd w HTML zatrzymuje build przed publikacją do rejestru, więc wadliwy obraz nigdy nie trafi do weryfikacji ani produkcji.
