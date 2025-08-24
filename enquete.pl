crime_type(vol).
crime_type(assassinat).
crime_type(escroquerie).

suspect(john).
suspect(mary).
suspect(alice).
suspect(bruno).
suspect(sophie).

has_motive(john, vol).
was_near_crime_scene(john, vol).
has_fingerprint_on_weapon(john, vol).

has_motive(mary, assassinat).
was_near_crime_scene(mary, assassinat).
has_fingerprint_on_weapon(mary, assassinat).
eyewitness_identification(mary, assassinat).

has_motive(alice, escroquerie).
has_bank_transaction(alice, escroquerie).

has_bank_transaction(bruno, escroquerie).
has_motive(bruno, escroquerie).

owns_fake_identity(sophie, escroquerie).

is_guilty(Suspect, vol) :-
    has_motive(Suspect, vol),
    ( was_near_crime_scene(Suspect, vol)
    ; has_fingerprint_on_weapon(Suspect, vol) ).

is_guilty(Suspect, assassinat) :-
    has_motive(Suspect, assassinat),
    was_near_crime_scene(Suspect, assassinat),
    ( has_fingerprint_on_weapon(Suspect, assassinat)
    ; eyewitness_identification(Suspect, assassinat) ).

is_guilty(Suspect, escroquerie) :-
    has_motive(Suspect, escroquerie),
    ( has_bank_transaction(Suspect, escroquerie)
    ; owns_fake_identity(Suspect, escroquerie) ).

evidence(vol, has_motive).
evidence(vol, was_near_crime_scene).
evidence(vol, has_fingerprint_on_weapon).

evidence(assassinat, has_motive).
evidence(assassinat, was_near_crime_scene).
evidence(assassinat, has_fingerprint_on_weapon).
evidence(assassinat, eyewitness_identification).

evidence(escroquerie, has_motive).
evidence(escroquerie, has_bank_transaction).
evidence(escroquerie, owns_fake_identity).

holds(S, C, has_motive) :- has_motive(S, C).
holds(S, C, was_near_crime_scene) :- was_near_crime_scene(S, C).
holds(S, C, has_fingerprint_on_weapon) :- has_fingerprint_on_weapon(S, C).
holds(S, C, eyewitness_identification) :- eyewitness_identification(S, C).
holds(S, C, has_bank_transaction) :- has_bank_transaction(S, C).
holds(S, C, owns_fake_identity) :- owns_fake_identity(S, C).

explain_guilt(Suspect, Crime, EvidenceFound) :-
    findall(Ev, (evidence(Crime, Ev), holds(Suspect, Crime, Ev)), EvidenceFound).

list_suspects(L) :- findall(S, suspect(S), L).
list_crimes(L)   :- findall(C, crime_type(C), L).

main :-
    write('Entrez le suspect:'), nl,
    read(Suspect),
    write('Entrez le type de crime:'), nl,
    read(Crime),
    ( is_guilty(Suspect, Crime) ->
        explain_guilt(Suspect, Crime, Evs),
        write('>>> Verdict : coupable. Indices valides: '), writeln(Evs)
    ;
        explain_guilt(Suspect, Crime, Evs),
        write('>>> Verdict : non coupable. Indices valides: '), writeln(Evs)
    ),
    halt.