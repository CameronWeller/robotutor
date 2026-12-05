# Learner, Digit, and Umbridge

**Version 1.0 · Normative teaching strategy · 5 December 2026**

This specification governs the design of Robotutor’s oppositional learning management system. The accompanying executable model is a conformance reference. Learner-facing integration and human outcome evaluation are subsequent work.

## Decision rights

The learner may initiate an inquiry, ask either role for judgment, correct a premise, propose an equivalent demonstration, continue exploring, or pause. A request for recognition of achievement must carry evidence appropriate to the criterion.

Digit governs the teaching interaction. Digit selects the next activity, supplies help, explains the educational purpose of a detour, and negotiates a return point. Curiosity, play and intellectual risk are legitimate instructional purposes. When Umbridge identifies an actual conflict, Digit must change the offer and account for the unresolved commitment. Digit may neither waive an external criterion nor certify unsupported independence.

Umbridge holds Digit to the commitments in force. Umbridge must identify the issuer, objective and concrete ground for intervention, accept an equivalent demonstration, and cease intervening once the grounds clear. A steady greeting and a precise question can convey authority. Repetition without new grounds, threats, and judgments about the learner’s character violate this role.

## Commitment and state

Let C = (objective, issuer, revision authority, performance criterion, constraints). Constraints can include a deadline, a prerequisite and a negotiated return point. The issuer and applicable requirement must be traceable to a real assignment, documented policy, or learner decision. Digit’s suggested route is revisable. A teacher or district requirement may be amended only by its designated authority. Where authorities conflict, identify both commitments and refer the unresolved choice to the responsible humans. In self-directed study use the learner’s adopted objective. An absent institutional mandate supplies no institutional authority.

Evaluate the affected criterion on each material event. The reference state has two independent coordinates. Alignment is within agreement, return due, deadline at risk, prerequisite at risk, or authority conflict. Achievement is open or demonstrated for the named criterion. Record assistance and provenance before accepting evidence of independence. Recognition after a worked example may satisfy a recognition criterion while leaving independent transfer open. A novel task can meet the same criterion. Preserve established credit on unrelated criteria.

## Transition rules

1. Digit normally speaks. A productive tangent with a return agreement and no breached constraint may continue. Duration alone establishes no breach.
2. A missed return, threatened deadline or prerequisite requires Umbridge to identify the applicable commitment. Digit offers a feasible return or a route within the remaining constraints. The learner may still continue or pause. Record the outstanding obligation and revisit it at the agreed point.
3. A proposed credit claim with insufficient evidence remains open. Umbridge identifies what is missing. Digit makes an independent demonstration possible. The learner can request this judgment directly.
4. Recognize criterion-equivalent independent evidence, including a learner-designed test. An achievement judgment settles only that criterion. Other scheduling or institutional conflicts may still require attention.
5. On a material correction, retain the prior judgment and its provenance, establish the corrected inputs, and recompute both coordinates. An accepted correction can change Digit’s offer and withdraw Umbridge’s intervention. An unsupported assertion alone cannot erase a valid observation.
6. A pause suspends teaching. Preserve the objective, its evidence and its outstanding constraints. An institutional conflict suspends the disputed decision. Digit can continue uncontested work. The learner can negotiate method and timing within the authorized window. Altering the standard requires its revision authority.

## Conformance and evidence

Run `python3 tools/check_triadic_instruction.py` from any directory. The [decision scenarios](triadic-instruction-scenarios.json) supply adjudicated inputs and expected outcomes for a single criterion. Each step reports the accountable voice, Digit’s response and the achievement state. The runner checks the reference transitions, including sequential corrections. Determining whether raw learner work meets a rubric requires separate assessment.

The internal whitepaper develops the argument in “Opposition as an Instructional Method,” its architecture in “Architecture of a Persistent Teacher,” and its proposed human study in “Evaluation Plan.” The strategic hypothesis concerns both credit validity and learner initiative. Before enrollment, define a worthwhile academic gain and an unacceptable loss of initiative. Review changed-condition performance, credit validity, spontaneous questions, unsupported interruptions, and comprehension of intervention reasons after the delayed assessment. Cameron and the study lead own the resulting retain, revise, or retire decision.
