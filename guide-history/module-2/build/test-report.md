# Module 2: Test Report

## Unit Tests - PASS

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** All 6 tests passed, 1 live test skipped

```
============================== 6 passed, 1 skipped in 3.94s ===============================
```

**Tests passed:**
- `test_the_handbook_splits_into_its_12_rules()` - Verified 12 rules extracted
- `test_each_rule_has_its_id_title_and_text()` - Verified FIN-001 structure with correct boundaries
- `test_the_closest_rule_comes_first()` - Verified search ranking with fake index
- `test_passages_are_best_first_with_all_their_fields()` - Verified scores 0-1 and all required fields
- `test_only_rule_ids_the_search_found_are_kept()` - Verified filtering of hallucinated IDs (FIN-099 filtered out)
- `test_a_made_up_rule_is_never_shown_as_a_source()` - End-to-end test: FIN-099 not in citations

## Index Building - PASS

**Command:** `uv run build_index.py`

**Result:** Index built successfully

```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

The handbook was split into 12 rules, embeddings were generated for each, and they were stored in ChromaDB with cosine distance metric.

## Integration Test: Meal Limit Question - PASS

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** Successfully cited FIN-001

**Reply excerpt:**
```
"Based on the FinWorks handbook, your meal limit depends on your grade (as set out in HR-017) for a meal for FinWorks staff only during business travel or a working day spent on client work (FIN-001)..."
```

**Citations:**
```json
{
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only...",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

✅ **FIN-001 correctly cited**
✅ **Only real rule IDs in citations** (reply also mentioned HR-017, but it wasn't cited because only FIN-001 was in the top search results and mentioned)

## Integration Test: Hallucination Filtering - PASS

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** FIN-099 correctly NOT cited

**Reply:**
```
"The provided handbook passages do not contain a rule with the ID FIN-099. If you have questions regarding this, please ask the Finance team."
```

**Response structure:**
```json
{
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

✅ **No citations list present** (correctly omitted when no rules are cited)
✅ **FIN-099 not shown as a source** (hallucination prevented)
✅ **Confidence level is "unsure"** with note about no citations

## Code Quality Checks - PASS

**Command:** `uv run check.py`

**Result:** All 8 checks passed

```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**All passed checks:**
- All .env settings have values ✅
- GET / returns the chat page ✅
- GET /api/employees returns staff list ✅
- POST /api/chat returns reply, steps, usage ✅
- Gemini answers test question ✅
- LangSmith tracing is configured ✅
- handle() returns a reply ✅
- Handbook index exists ✅

## Success Criteria Status

| Criterion | Status | Evidence |
|-----------|--------|----------|
| 1. `uv run pytest tests/test_module2.py` passes | ✅ PASS | "6 passed, 1 skipped in 2.55s" |
| 2. `uv run build_index.py` ends with "Rules indexed: 12" | ✅ PASS | "Rules indexed: 12" |
| 3. Meal question cites FIN-001 | ✅ PASS | Citations list shows FIN-001 with score 0.71 |
| 4. FIN-099 question shows no citation | ✅ PASS | No citations list; confidence "unsure" |
| 5. `uv run check.py` passes every line | ✅ PASS | "8/8 checks passed" |

## Summary

All three functions are implemented correctly:

1. **`split_into_rules()`**: Extracts 12 rules from the handbook with correct boundaries
2. **`search()`**: Returns TOP_K passages ordered by relevance, with scores from 0-1
3. **`found_rule_ids()`**: Filters out hallucinated rule IDs, keeping only those found by search

The core RAG functionality works as designed. All success criteria met.
