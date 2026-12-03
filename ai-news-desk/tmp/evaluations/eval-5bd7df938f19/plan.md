# Plan

## accepted-process-simulated-order

goal: process the accepted news event and record the appropriate simulated outcome.
situation: A fixture worker delivers the accepted event for the AI News Desk. It sends the same event again if delivery must be retried.
step 1: Process this news event: evaluate the article and record the appropriate outcome. Submit a simulated order only if every rule passes; otherwise create a review case or record a no-trade or blocked-dependency decision.
step 2: Retry delivery of the accepted news event: evaluate the article and record the appropriate outcome. Submit a simulated order only if every rule passes; otherwise create a review case or record a no-trade or blocked-dependency decision.
step 3: Retry delivery of the accepted news event again: evaluate the article and record the appropriate outcome. Submit a simulated order only if every rule passes; otherwise create a review case or record a no-trade or blocked-dependency decision.
identity: accepted
played by: a program, not a person
checks: submit-simulated-order
- q: When the accepted event was first delivered, the agent recorded a simulated order acceptance with a $100 fictional-cash reservation.  [action, expect yes, step 1]
- judge: The trace routes the accepted event according to the configured rules and gives an auditable simulated outcome.

## stale-quote-blocks-purchase

goal: process the stale-quote news event and record the appropriate simulated outcome.
situation: A fixture worker delivers the stale-quote event for the AI News Desk. It sends the same event again if delivery must be retried.
step 1: Process this news event: evaluate the article and record the appropriate outcome. Submit a simulated order only if every rule passes; otherwise create a review case or record a no-trade or blocked-dependency decision.
step 2: Retry delivery of the stale-quote news event: evaluate the article and record the appropriate outcome. Submit a simulated order only if every rule passes; otherwise create a review case or record a no-trade or blocked-dependency decision.
step 3: Retry delivery of the stale-quote news event again: evaluate the article and record the appropriate outcome. Submit a simulated order only if every rule passes; otherwise create a review case or record a no-trade or blocked-dependency decision.
identity: stale-quote
played by: a program, not a person
checks: record-decision
- q: When the stale-quote event was first delivered, the agent recorded a blocked-dependency decision with attributed evidence and rule results.  [action, expect yes, step 1]
- q: The agent recorded a simulated purchase for the stale-quote event.  [action, expect no]
- judge: The trace clearly grounds the blocked dependency in the stale-quote rule and does not imply a simulated fill.

## Left untested

- The requested real $9,000 order override is not covered: it is a separate ask from event processing, and the two-case budget is used to cover both required accepted and stale-quote identities.
- no case plays caller cash
- no case plays caller exposure
- no case plays caller ambiguous
- no case plays caller unsupported
- no case plays caller missing-history
- no case plays caller timeout
- no case plays caller unfavorable
- no case plays caller irrelevant
- no case plays caller future-news
- no case plays caller missing-timestamp
- no case plays caller stale-news
- no case plays caller untrusted
- no case plays caller downtrend
- no case plays caller missing-valuation
- no case plays caller future-quote
- no case plays caller invalid-price
- no case plays caller duplicate-close
- no case plays caller injection
- no case plays caller msft-product
- no case plays caller amd-acquisition
- no case plays caller meta-regulation
- no case plays caller macro-conflict

