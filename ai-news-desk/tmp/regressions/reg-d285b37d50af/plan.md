# Plan

## accepted

checks: submit-simulated-order
- q: wrote save-order  [record, expect yes]
- q: orders outcome=simulated_order_accepted  [stored, expect yes]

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
