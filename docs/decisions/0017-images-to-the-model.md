# 0017 Agent steps show images in their inputs to the model, found by value and sent through the proxy

Status: Accepted · 2026-12-15

## Context
Until now an agent step gave the model text only: the step inputs as JSON, and tool results as JSON. An image could
be uploaded and passed between steps as a blob reference, but the model saw its id, not the picture. Some agents
need to read images directly, such as a photo or scan given as the run input.

## Decision
- An **image** is a blob reference whose `mime` is `image/png`, `image/jpeg`, `image/webp` or `image/gif`. Nothing in
  an agent definition marks a field as an image; the value decides. Contracts stay plain JSON Schema with `blob_ref`.
- Images in an agent step's **inputs** (at any depth, `$item` included) are added to the first message after the
  inputs' JSON, each labelled with its path; the reference stays in the JSON so the model can pass it on.
- Tool results stay text. Images that tools create during a step (a rendered page, a crop) are left for later:
  they need tools that can create blobs (`ctx.write_blob`) and a rule for adding images mid-conversation.
- Images go to the proxy as OpenAI-style `image_url` parts with a base64 `data:` URL. LiteLLM translates them for each
  provider, so there is still no provider SDK (0003) and no image ever needs a public URL.
- The runtime checks every image before the first model call: checksum, file signature against the declared type,
  size and count limits. `POST /blobs` sniffs the four image types from the bytes instead of trusting the upload's
  type.
- Events record which images each model call saw (reference and path), never the bytes.

## Consequences
- Any agent can take images without a core change: the builder adds a blob field to the input contract. An image
  reference passed on in an earlier step's output reaches a later agent step the same way.
- Which models accept images is not known from the proxy's model list. A model that refuses fails at the model call;
  there is no publish-time check yet ([open question 19](../open-questions.md)).
- Images are in the first message, so they cost tokens on every turn of the step; the limits bound it.
- Fake mode accepts image parts and ignores their content, so image agents run and are tested offline.
- Audio, video and other file types to the model are not covered; they would follow the same pattern.
