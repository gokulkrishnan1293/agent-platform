import Markdown from 'react-markdown';

/** A skill body rendered as the model will read it (headings, lists, emphasis, code). */
export function MarkdownPreview({ body }: { body: string }) {
  return (
    <div className="flex min-h-64 flex-col gap-2 rounded-md border border-line-2 bg-card p-4 text-sm leading-relaxed [&_code]:font-mono [&_h1]:font-serif [&_h1]:text-2xl [&_h2]:font-serif [&_h2]:text-xl [&_li]:ml-5 [&_ol]:list-decimal [&_ul]:list-disc">
      {body.trim() ? <Markdown>{body}</Markdown> : <p className="text-muted">Nothing written yet.</p>}
    </div>
  );
}
