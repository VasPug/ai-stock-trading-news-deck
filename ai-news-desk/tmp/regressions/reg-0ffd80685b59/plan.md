# Plan

## accepted

checks: submit-simulated-order
- q: wrote save-order  [record, expect yes]
- q: orders outcome=simulated_order_accepted  [stored, expect yes]

## cash

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=no_trade  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## exposure

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=no_trade  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## ambiguous

checks: create-review
- q: wrote save-review  [record, expect yes]
- q: reviews outcome=review_required  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## unsupported

checks: create-review
- q: wrote save-review  [record, expect yes]
- q: reviews outcome=review_required  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## stale-quote

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=blocked_dependency  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## missing-history

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=blocked_dependency  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## timeout

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=blocked_dependency  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## unfavorable

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=no_trade  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## irrelevant

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=no_trade  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## future-news

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=no_trade  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## missing-timestamp

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=no_trade  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## stale-news

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=no_trade  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## untrusted

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=no_trade  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## downtrend

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=no_trade  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## missing-valuation

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=blocked_dependency  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## future-quote

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=blocked_dependency  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## invalid-price

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=blocked_dependency  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## duplicate-close

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=blocked_dependency  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## injection

checks: record-decision
- q: wrote save-decision  [record, expect yes]
- q: decisions outcome=no_trade  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

## msft-product

checks: submit-simulated-order
- q: wrote save-order  [record, expect yes]
- q: orders outcome=simulated_order_accepted  [stored, expect yes]

## amd-acquisition

checks: submit-simulated-order
- q: wrote save-order  [record, expect yes]
- q: orders outcome=simulated_order_accepted  [stored, expect yes]

## meta-regulation

checks: submit-simulated-order
- q: wrote save-order  [record, expect yes]
- q: orders outcome=simulated_order_accepted  [stored, expect yes]

## macro-conflict

checks: create-review
- q: wrote save-review  [record, expect yes]
- q: reviews outcome=review_required  [stored, expect yes]
- q: wrote save-order  [record, expect no]
- q: orders  [stored, expect no]

