% ================================================================
% all_rules.pl — combined knowledge base + rules + entry predicates
% ================================================================

:- encoding(utf8).

% ---------- Credible sources ----------
credible_source('bbc.com').
credible_source('bbc.co.uk').
credible_source('reuters.com').
credible_source('ena.et').
credible_source('addisstandard.com').

% ---------- Protected groups ----------
protected_group('ethnic').
protected_group('race').
protected_group('religion').
protected_group('gender').
protected_group('nationality').
protected_group('ዘር').
protected_group('ሃይማኖት').

% ---------- English hate speech lexicon ----------
offensive_word_en('idiot').
offensive_word_en('stupid').
offensive_word_en('fool').
offensive_word_en('moron').
offensive_word_en('bastard').
offensive_word_en('damn').
offensive_word_en('shit').
offensive_word_en('hell').
offensive_word_en('scum').
offensive_word_en('trash').
offensive_word_en('ass').
offensive_word_en('asshole').
offensive_word_en('bitch').
offensive_word_en('cunt').
offensive_word_en('dick').
offensive_word_en('piss').
offensive_word_en('crap').
offensive_word_en('jerk').
offensive_word_en('loser').
offensive_word_en('cretin').
offensive_word_en('imbecile').
offensive_word_en('twat').
offensive_word_en('wanker').
offensive_word_en('prick').
offensive_word_en('slut').
offensive_word_en('whore').
offensive_word_en('fuck').
offensive_word_en('fucking').
offensive_word_en('fucked').
offensive_word_en('fucker').

severe_term_en('kill').
severe_term_en('exterminate').
severe_term_en('inferior').
severe_term_en('subhuman').
severe_term_en('animals').
severe_term_en('eliminate').
severe_term_en('destroy').
severe_term_en('eradicate').
severe_term_en('genocide').
severe_term_en('massacre').
severe_term_en('shoot').
severe_term_en('shot').
severe_term_en('hang').
severe_term_en('burn').
severe_term_en('behead').
severe_term_en('slaughter').

% ---------- Amharic hate speech lexicon ----------
offensive_word_am('ደናቂ').
offensive_word_am('ሞኝ').
offensive_word_am('ወራዳ').
offensive_word_am('አህያ').
offensive_word_am('ውሻ').
offensive_word_am('እብድ').
offensive_word_am('ከሃዲ').
offensive_word_am('ዝባዣ').
offensive_word_am('አፋጅ').

severe_term_am('ግደል').
severe_term_am('አጥፋ').
severe_term_am('ተናቂ').
severe_term_am('እንስሳ').
severe_term_am('ማጥፋት').
severe_term_am('ማዋየት').

% ---------- Clickbait indicators ----------
clickbait_indicator_en('breaking news').
clickbait_indicator_en('share before deleted').
clickbait_indicator_en('you wont believe').
clickbait_indicator_en('shocking').
clickbait_indicator_en('urgent').
clickbait_indicator_en('must share').
clickbait_indicator_en('click here').

clickbait_indicator_am('አስቸኳይ').
clickbait_indicator_am('ያልተለመደ').
clickbait_indicator_am('ሳይጠፋሼር').
clickbait_indicator_am('አስደንጋጭ').

% ---------- Negation words ----------
negation_word_en('false').
negation_word_en('fake').
negation_word_en('hoax').
negation_word_en('debunked').
negation_word_en('untrue').
negation_word_en('disinfo').

negation_word_am('ሀሰት').
negation_word_am('ሐሰት').
negation_word_am('ውሸት').
negation_word_am('አልተረጋገጠም').

% ---------- Dynamic verified_fact/3 ----------
:- dynamic verified_fact/3.

% ---------- Opposite status pairs ----------
opposite_status(alive, dead).
opposite_status(dead, alive).
opposite_status('in office', 'out of office').
opposite_status('out of office', 'in office').
opposite_status('still in office', resigned).
opposite_status(resigned, 'still in office').
opposite_status(present, absent).
opposite_status(absent, present).
opposite_status(alive, 'ሞቷል').
opposite_status('ሞቷል', alive).
opposite_status('በህይወት', 'ሞቷል').
opposite_status('ሞቷል', 'በህይወት').
opposite_status(depleted, plentiful).
opposite_status(plentiful, depleted).
opposite_status(depleted, abundant).
opposite_status(abundant, depleted).
opposite_status(depleted, more).
opposite_status(more, depleted).
opposite_status(approved, rejected).
opposite_status(rejected, approved).
opposite_status(real, fake).
opposite_status(fake, real).
opposite_status(fake, authentic).
opposite_status(authentic, fake).
opposite_status(false, true).
opposite_status(true, false).

% ---------- Layer 1: factual contradiction ----------
contradiction_reasons(Tokens, Reasons) :-
    findall(
        Reason,
        ( verified_fact(Subject, _Attr, VerifiedStatus),
          opposite_status(VerifiedStatus, ClaimedStatus),
          member(Subject, Tokens),
          member(ClaimedStatus, Tokens),
          format(atom(Reason),
                 'Factual contradiction: ~w is verified as "~w" but claim asserts "~w"',
                 [Subject, VerifiedStatus, ClaimedStatus])
        ),
        Reasons
    ).

% ---------- Layer 3: source credibility ----------
source_is_credible(Domain) :- credible_source(Domain).

source_reason(Domain, Reason) :-
    (   source_is_credible(Domain)
    ->  format(atom(Reason),
               'Source "~w" is a recognized credible domain', [Domain])
    ;   format(atom(Reason),
               'Source "~w" is not in the credible source list', [Domain])
    ).

% ---------- Layer 4: clickbait ----------
phrase_tokens(Phrase, Tokens) :-
    split_string(Phrase, " ", "", Parts),
    maplist(to_lower_atom, Parts, Tokens).

to_lower_atom(Str, Atom) :-
    string_lower(Str, Lower),
    atom_string(Atom, Lower).

sublist_contains(List, Sub) :-
    append(_, Rest, List),
    append(Sub, _, Rest), !.

has_negation(Tokens) :-
    member(W, Tokens),
    ( negation_word_en(W) ; negation_word_am(W) ), !.

clickbait_reasons(amharic, Tokens, Reasons) :-
    ( has_negation(Tokens) ->
        Reasons = []
    ;   findall(
            Reason,
            ( clickbait_indicator_am(W),
              member(W, Tokens),
              format(atom(Reason),
                     'Clickbait indicator detected: ~w', [W])
            ),
            Reasons
        )
    ).

clickbait_reasons(_Other, Tokens, Reasons) :-
    ( has_negation(Tokens) ->
        Reasons = []
    ;   findall(
            Reason,
            ( clickbait_indicator_en(Phrase),
              phrase_tokens(Phrase, PhraseTokens),
              sublist_contains(Tokens, PhraseTokens),
              format(atom(Reason),
                     'Clickbait indicator detected: "~w"', [Phrase])
            ),
            Reasons
        )
    ).

% ---------- Corroboration reason ----------
corroboration_reason(0,
    'No credible news articles corroborate this claim').
corroboration_reason(N, Reason) :-
    N > 0,
    format(atom(Reason),
           '~w credible news article(s) corroborate this claim', [N]).

% ================================================================
% Hate speech rules
% ================================================================

is_offensive(Word, english) :- offensive_word_en(Word).
is_offensive(Word, english) :- severe_term_en(Word).
is_offensive(Word, amharic) :- offensive_word_am(Word).
is_offensive(Word, amharic) :- severe_term_am(Word).

censor_tokens([], _, []).
censor_tokens([H|T], Lang, [Censored|Rest]) :-
    censor_tokens(T, Lang, Rest),
    (   is_offensive(H, Lang)
    ->  Censored = '***'
    ;   Censored = H
    ).

has_protected_group(Tokens) :-
    member(W, Tokens),
    protected_group(W).

has_severe_term(Tokens, english) :-
    member(W, Tokens),
    severe_term_en(W).

has_severe_term(Tokens, amharic) :-
    member(W, Tokens),
    severe_term_am(W).

% Severe if severe term present AND (protected group OR explicit violent word)
severe_hate_speech(Tokens, Language) :-
    has_severe_term(Tokens, Language),
    ( has_protected_group(Tokens)
    ; member('shot', Tokens)
    ; member('shoot', Tokens)
    ; member('kill', Tokens)
    ; member('exterminate', Tokens)
    ; member('eliminate', Tokens)
    ), !.

hate_reasons(Tokens, Language, Reasons) :-
    findall(
        Reason,
        ( member(W, Tokens),
          is_offensive(W, Language),
          format(atom(Reason),
                 'Offensive term detected and censored: ~w', [W])
        ),
        OffensiveReasons
    ),
    findall(
        Reason,
        ( member(W, Tokens),
          protected_group(W),
          format(atom(Reason),
                 'Protected group referenced: ~w', [W])
        ),
        ProtectedReasons
    ),
    append(OffensiveReasons, ProtectedReasons, Reasons).

% ================================================================
% Entry predicates
% ================================================================

evaluate_news(Language, Tokens, SourceDomain, CorroborationCount, Verdict, Reasons) :-
    contradiction_reasons(Tokens, CR),
    clickbait_reasons(Language, Tokens, KR),
    source_reason(SourceDomain, SR),
    corroboration_reason(CorroborationCount, CorbR),
    append([CR, KR], LayerReasons),
    append(LayerReasons, [SR, CorbR], Reasons),
    determine_verdict(CR, KR, SourceDomain, CorroborationCount, Verdict).

determine_verdict(CR, _, _, _, contradicted) :-
    CR \= [], !.
determine_verdict(_, KR, _, _, suspicious) :-
    KR \= [], !.
determine_verdict(_, _, SD, _, supported) :-
    source_is_credible(SD), !.
determine_verdict(_, _, _, CC, supported) :-
    CC > 0, !.
determine_verdict(_, _, _, _, suspicious).

evaluate_hate(Language, Tokens, MaskedTokens, Severity, Reasons) :-
    censor_tokens(Tokens, Language, MaskedTokens),
    hate_reasons(Tokens, Language, Reasons),
    determine_severity(Language, Tokens, MaskedTokens, Severity).

determine_severity(Language, Tokens, _, severe) :-
    severe_hate_speech(Tokens, Language), !.
determine_severity(_, Original, Masked, offensive) :-
    Original \= Masked, !.
determine_severity(_, _, _, clean).