-- Write footnotes inline (^[...]) so that notes converted in separate pandoc calls never share a number.
function Note(n)
  local s = pandoc.write(pandoc.Pandoc(n.content), "markdown-smart", { wrap_text = "none" })
  s = s:gsub("\n+$", ""):gsub("\n\n", " "):gsub("\n", " ")
  return pandoc.RawInline("markdown", "^[" .. s .. "]")
end
