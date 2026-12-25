# Lecture 2: How large language models work

Notes only. This lecture had no code.

## An LLM predicts the next token

"Capital of India is" → **LLM** → "Capital of India is Delhi"

The output goes back in as the new input, and the model predicts again. This repeats until the answer is finished.

## Tokens

Input → tokenizer → tokens → token IDs

- A token can be a set of characters, a word or a symbol.
- Not every word becomes one token. Sometimes it breaks into parts, like "Auto", that can be reused in other words. This gives a rich vocabulary.
- Each token has an ID. The number is fixed in the model's vocabulary, but it has no meaning by itself.
- The model needs the token and its position to predict.

## Vector embeddings

An embedding is a list of numbers that holds the meaning of a token. A simple example with made-up scores:

| Word | Royalty | Food | Living | Tech |
|---|---|---|---|---|
| king | 0.95 | 0.01 | 0.91 | 0.02 |
| banana | 0.01 | 0.97 | 0.2 | 0.01 |
| php | 0.01 | 0.001 | 0.09 | 0.98 |

## Attention

Example: searching for a course.

- **Q, query:** what I am looking for, "best Java course"
- **K, key:** what each course is about, used to find the matches
- **V, value:** the information inside the best matching courses

Attention compares the query with every key, then takes more information from the values that match best.

## Transformers

Input → T1 → T2 → T3 → token predicted → next, and so on

Transformer blocks do the attention work. More blocks means more cost.

## Picking the next token

- **Greedy:** the token with the highest probability is picked.
- **Sampling:** a random pick, where tokens with a higher probability are more likely to be chosen.
- **Temperature:** low means less creative, high means more creative.

## ChatGPT and a raw LLM

Client ↔ server ↔ LLM

- A raw LLM just predicts the next token. Its training stops at a cutoff date, so it has no real-time information.
- ChatGPT is an app around an LLM. It has tools for things like web search and calculation.

Course: [Coder Army, Forward Deployed Engineer Full Course](https://github.com/adityatandon15/Forward-Deployed-Engineer-Full-Course)
