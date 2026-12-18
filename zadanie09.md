# HELP log_attempts_total Total number of log attempts
# TYPE log_attempts_total counter
log_attempts_total{found="True"} 16.0
log_attempts_total{found="False"} 22.0
# HELP log_attempts_created Total number of log attempts
# TYPE log_attempts_created gauge
log_attempts_created{found="True"} 1.7975872595636625e+09
log_attempts_created{found="False"} 1.7975872696822598e+09

{found="True"} 16.0
{found="False"} 22.0

Dlaczego etykietą jest tylko found, a nie hash_prefix? 
prywatność — metryki nie powinny ujawniać prefiksów sprawdzanych haseł,
wydajność/liczba szeregów czasowych — found ma tylko dwie wartości, natomiast hash_prefix ma ich ogromną liczbę (każdy unikalny prefiks tworzyłby w Prometheusie osobny szereg czasowy).

Co się dzieje z licznikiem po docker compose up -d --build log i dlaczego? 
Licznik resetuje się do zera, ponieważ prometheus-client przechowuje go wyłącznie w pamięci RAM procesu Pythona, a przebudowa i restart tworzą nowy kontener z pustą pamięcią.

zad 2

Workflow z jobem build-log: https://github.com/mhorowska/breach-checker/actions/runs/50275380599

Wynik kroku "Usługa log zapisała próbę" z joba verify:
```
Run docker compose logs log | grep "'hash_prefix': '7c4a8'"
time="2026-12-18T10:24:57Z" level=warning msg="The \"GRAFANA_PASSWORD\" variable is not set. Defaulting to a blank string."
log-1  | log: {'time': '2026-12-18T10:24:57+00:00', 'hash_prefix': '7c4a8', 'found': True}
```

Test dymny sprawdza logi usługi log, aby upewnić się, że backend faktycznie komunikuje się z usługą log i że żądania są prawidłowo rejestrowane. Odpowiedź dla użytkownika pochodzi z backendu, ale weryfikacja logów potwierdza, że cała architektura mikroserwisowa działa poprawnie end-to-end, włączając w to asynchroniczne logowanie żądań.


zad 3
1. Przed dodaniem do bazy
{ "found": false } czas: 0.052190s

2. Po INSERT INTO leaked_hashes (wciąż z cache)
{ "found": false } czas: 0.010457s

3. TTL i DEL w Redisie
TTL: (integer) 190
DEL: (integer) 1

4. Po usunięciu klucza z cache
{ "found": true } czas: 0.052093s

5. Przy zatrzymanym Redisie
{ "found": true } czas: 4.029285s

Linie z logów backendu (check: hash=...):
backend-1  | check: hash=bc454... cache=miss
backend-1  | check: hash=bc454... cache=hit
backend-1  | check: hash=bc454... cache=miss
backend-1  | check: hash=bc454... cache=niedost─Öpny


Dlaczego backend odpowiadał false, choć skrót był w bazie? 
Ponieważ przy pierwszym sprawdzeniu wynik "0" (false) zapisał się w cache (Redis) z czasem życia (TTL) 300 sekund. Przy kolejnym zapytaniu nastąpiło trafienie w cache (hit), więc backend zwrócił starą, nieaktualną wartość bez pytania bazy PostgreSQL.

Jak można to naprawić (dwa sposoby)? 
Usuwać/unieważniać (inwalidować) klucz w Redisie przy każdym dodaniu lub modyfikacji skrótu w bazie,
znacznie skrócić TTL (czas życia kluczy), choć zmniejsza to skuteczność cache.

Co by się stało przy zatrzymanym Redisie bez except redis.RedisError? 
Nieobsłużony wyjątek przerwałby obsługę żądania i backend zwracałby użytkownikom błąd serwera (500 Internal Server Error), zamiast zapytać bazę bezpośrednio.