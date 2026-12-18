import { marked } from 'marked'
import katex from 'katex'
import DOMPurify from 'dompurify'

marked.setOptions({
  breaks: true,
  gfm: true,
})

function renderLatex(text) {
  const placeholders = []
  const stash = (html) => {
    const token = `@@KATEX_${placeholders.length}@@`
    placeholders.push(html)
    return token
  }

  // Display math: $$...$$ and \[...\]
  let out = text.replace(/\$\$([\s\S]+?)\$\$/g, (_, expr) => {
    try {
      return stash(katex.renderToString(expr.trim(), { displayMode: true, throwOnError: false }))
    } catch {
      return expr
    }
  })

  out = out.replace(/\\\[([\s\S]+?)\\\]/g, (_, expr) => {
    try {
      return stash(katex.renderToString(expr.trim(), { displayMode: true, throwOnError: false }))
    } catch {
      return expr
    }
  })

  // Inline math: \(...\) and $...$
  out = out.replace(/\\\((.+?)\\\)/g, (_, expr) => {
    try {
      return stash(katex.renderToString(expr.trim(), { displayMode: false, throwOnError: false }))
    } catch {
      return expr
    }
  })

  out = out.replace(/\$([^\s$][^$\n]*?[^\s$]|[^\s$])\$/g, (_, expr) => {
    try {
      return stash(katex.renderToString(expr.trim(), { displayMode: false, throwOnError: false }))
    } catch {
      return expr
    }
  })

  return { out, placeholders }
}

export function renderMarkdown(rawText) {
  if (!rawText) return ''
  const { out, placeholders } = renderLatex(String(rawText))
  let html = marked.parse(out)
  placeholders.forEach((rendered, i) => {
    html = html.replace(`@@KATEX_${i}@@`, rendered)
  })
  return DOMPurify.sanitize(html, {
    ADD_TAGS: ['math', 'semantics', 'mrow', 'mi', 'mo', 'mn', 'msup', 'msub', 'mfrac', 'msqrt', 'annotation'],
    ADD_ATTR: ['style', 'class', 'aria-hidden', 'xmlns', 'encoding'],
  })
}
