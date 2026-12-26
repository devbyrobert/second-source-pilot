# Provider instructions

The [main README](../README.md) gives the offline replay commands.

## Optional provider run

The plain HTTPS client reads exact user messages from runs.tsv and the sealed prompt files. It does not send the answer, case ID, previous conversation, system prompt or another arm. The provider can supply its own system instructions. This is a new experiment. The local tests use dummy values. The saved API run came from a separate session.

Use a separate shell for requests. The client reads OPENAI_API_KEY or ANTHROPIC_API_KEY only at run time. Never put a credential in an argument or file. The client uses the standard library only. Run score_api.py separately with an empty environment for package code.

The [OpenAI Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create) includes cached input in the input count. The [Anthropic Messages API](https://platform.claude.com/docs/en/api/messages/create) reports [cache reads and writes separately](https://platform.claude.com/docs/en/build-with-claude/prompt-caching). Supply all applicable prices in dollars per million tokens. Cached and write prices default to the input price. A provider can cache automatically. The client counts reported writes separately. For Astra use the default 30-minute [write rate](https://developers.openai.com/api/docs/guides/prompt-caching). Use the highest applicable rate if rates change with input length. The budget covers token charges at the supplied rates.

Set PROVIDER to openai or anthropic. Set MODEL, INPUT_PRICE, OUTPUT_PRICE, CACHED_PRICE, WRITE_PRICE and LIMIT_USD for that provider. Run the following from the folder with runs.tsv. The first command is local. The second sends public case prompts and can incur charges.

```sh
nice -n 19 env -i PATH="$PATH" python3 -B harness/test_api_run.py -v
nice -n 19 python3 -B harness/api_run.py --provider "$PROVIDER" --model "$MODEL" \
  --arms BR,W,CR --cases F01,F02 --draws 1 --jobs 1 --max-tokens 1024 \
  --input-price "$INPUT_PRICE" --output-price "$OUTPUT_PRICE" \
  --cached-price "$CACHED_PRICE" --write-price "$WRITE_PRICE" \
  --dollars "$LIMIT_USD" --out replies.jsonl
```

Omit --cases for all available cases in the named arms. B, C, D, B2, B3, BR, CR, DR and W have different case sets. Historical IDs start with H. For historical parents use BR, CR, DR and B2. The paired arms DR2, W2 and CM also include the repaired versions. Choose 1 to 8 workers. Each draw uses a fresh message. Each invocation has a separate budget and requires a new output file. The client writes one record per attempt.

The client reserves the full output allowance and one input token per request byte plus 256 tokens for overhead. It can stop early if the next reservation exceeds the remaining budget. It settles completed calls with actual reported tokens and the prices supplied. Calls in flight still finish. Missing usage stops the queue and makes the total unknown. An incomplete reply with known usage counts toward cost. The client records that reply and continues. It exits with a nonzero status after a partial run. The client never retries. A provider charge above its reservation cannot be undone. The token budget cannot guarantee a billing limit for hidden charges or incorrect prices.

After the run, use the Python interpreter in the isolated replay environment. Set PYTHON to its absolute path. This command gives the scorer no provider credentials.

```sh
nice -n 19 env -i PATH="$PATH" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  VECLIB_MAXIMUM_THREADS=1 "$PYTHON" -B harness/score_api.py replies.jsonl scores.tsv
```

Compare rows only within a provider, model, draw and case set. An invalid reply and an unavailable call are separate from a miss. Review the doubt column. An interrupted or budget-limited run has no rows for unsent items.

## Historical pairs

The first provider run is already complete. The [case scores](../state.md#scores-for-each-pair) show all three draws. Replay also checks the results without H04 and H07. It tests both sets of CM answers where the two prompt texts match. Inspect [paired.tsv](../paired.tsv) or use replay.py to check it without a model. The first draw used 60 calls. Two later draws used 120 more. The scorer excludes one invalid answer in draw three. It keeps all scores separate by draw.

[DR2](../seals/DR2.json) reviews each parent and repair. [W2](../seals/W2.json) writes tests from the same functions. Both ask for an independent formula, a unit check and a limit. [CM](../seals/CM.json) withholds code and equations. H01 to H10 denote parents. R01 to R10 denote repairs. Five CM pairs share the same prompt. The scorer checks hashes, prompt text and request times for these three arms.

For an optional repeat of all three draws, set OPENAI_API_KEY in the process environment. Do not write it in a command. Start in the folder with paired.tsv. This command makes paid calls. Do not run it to inspect the existing data.

```sh
nice -n 19 python3 -B harness/api_run.py --provider openai --model gpt-6.3-astra --reasoning medium --arms DR2,W2,CM --draws 3 --jobs 2 --max-tokens 12000 --input-price 8 --cached-price 0.4 --write-price 10 --output-price 40 --dollars 4 --out pairs-three.jsonl
```

Three draws need 180 calls. Expect about 141,000 tokens and $1.90 at the [Astra rates](https://developers.openai.com/api/docs/models/gpt-6.3-astra) if usage stays similar. The saved run used 112,155 input tokens and 29,278 output tokens. The estimated cost was $1.9048912. The example uses two workers and a $4 token budget for a new run. The maximum output includes reasoning. Actual usage can differ. The client can finish early.

For the offline scorer above, use pairs-three.jsonl as input and a new TSV file as output.
