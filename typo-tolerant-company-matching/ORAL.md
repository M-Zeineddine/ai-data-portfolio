# Seven-minute presentation and three-minute Q&A

Rehearse with the actual group and edit the role recap to reflect what each person did. The proposed roles below are for rehearsal.

| Time | Speaker | What to say or show |
|---|---|---|
| 0:00–2:00 | Student 1 | Slides 1–2. We link a typed company name to its LEI. The ZIP supplied 14,229 companies and 1,000 inputs with answer keys. Explain normalization and why we chose trigrams for character-level typos. |
| 2:00–3:30 | Student 2 | Slide 3. Run the demo or read the captured result. Point out the extra 5 in the input, the empty exact result and the correct fuzzy LEI. Explain what 0.8125 measures, then state both accuracy figures. |
| 3:30–5:00 | Student 3 | Slide 4. Explain the sequential scan and the bitmap index scan. Show all six timings and the medians. Mention the warm-up, one input and index space cost. |
| 5:00–6:00 | Student 4 | Slide 5. Explain the OSTAA PARIS miss, ambiguous normalized names and why automatic linking needs more validation. |
| 6:00–7:00 | Student 4 | Slide 5. Briefly recap the team's actual contributions and what each person verified. Close with the measured accuracy gain and the benchmark scope. |
| 7:00–10:00 | All four | Q&A. Each person should practise every answer below. |

### Practice questions

- **Why compare LEIs?** A name can be shared or written differently. The LEI is the record's identifier and the answer key provides that identifier.
- **What does the 0.30 cutoff do?** It determines which candidates pass the trigram filter. Raising it usually rejects more inputs. Here it was fixed before measuring and was not calibrated against separate validation data.
- **Why can the answer still be wrong?** Extra words such as a city can dominate a short name. Identical cleaned names can refer to distinct entities. The tie-break picks one consistently without business context.
- **Why store normalized text?** The accent-removal dictionary can change. PostgreSQL can index the stored text without treating the normalization function as immutable.
- **What changed after GIN?** PostgreSQL could use shared trigrams to nominate candidates, recheck those candidates and sort the remainder by score. The threshold and the matching rule stayed the same.
- **Does a 276× result apply to every query?** This ratio came from one typo, three warm runs on each plan, on one machine. Different names can have very different candidate counts.
- **Why is exact only 12.4%?** The set was supplied as noisy inputs. Normalization handles formatting changes. It cannot remove a duplicated digit or fix a transposed letter.
- **How would you decide when to auto-link?** Validate on independent data, including names with no match. Check wrong predictions and how often the system abstains at candidate thresholds.

