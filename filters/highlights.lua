-- The thesis `highlights` environment: a pale blue box with a grey rim. Pandoc reads it as a Div of class highlights.
-- The web edition styles it with thesis.css; the print edition wraps it in the tcolorbox defined in header-includes.
function Div(el)
  if el.classes:includes("highlights") and FORMAT:match("latex") then
    table.insert(el.content, 1, pandoc.RawBlock("latex", "\\begin{highlights}"))
    table.insert(el.content, pandoc.RawBlock("latex", "\\end{highlights}"))
    return el
  end
end
