# Review rules

Read this file when the user accepts a review of an exploration or of proposals.

## Run the review

1. Use a reviewer from another model family when the harness offers one (a delegate, a sub-agent or a
   second session). Otherwise use a fresh sub-agent of the same model.
2. Send only the material the user allows: the doc and the files and sources it cites. Do not send private
   data that the doc itself does not contain.
3. Give the reviewer this stance (copy it into the brief):

   > READ-ONLY REVIEW. Do not edit, create or commit any file. Do not run commands that change state.
   > Check each claim that decides something against the code and current primary sources.
   > Report findings by severity (High, Medium, Low). Give file:line or a URL for each finding.
   > Say what is wrong, why it matters, and what would fix it.
   > Also say what is good and must not change.

4. Ask for a short verdict at the end: ready, revise, or rethink.

## Fold in the findings

1. Assess each finding yourself: accept, partly accept or reject. Give a one-line reason. Check the claim
   when it is surprising; a reviewer can be wrong.
2. Fold the accepted findings into the doc. Do not keep a separate review file.
3. Add or update the "Review disposition" table in the doc: ID, severity, finding, decision, change.
4. Do not start another round on your own. After large changes, offer a new round; run it only when
   the user says yes. Stop when no High finding is open (new or old), and say so.
5. Tell the user the verdict, the main changes and any rejected finding with its reason.
