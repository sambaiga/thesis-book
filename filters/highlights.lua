-- The thesis `highlights` environment: a pale blue box with a grey rim. Pandoc reads it as a Div of class highlights.
-- The web edition styles it with thesis.css; the print edition wraps it in the tcolorbox defined in header-includes.
function Div(el)
  if el.classes:includes("highlights") and FORMAT:match("latex") then
    table.insert(el.content, 1, pandoc.RawBlock("latex", "\\begin{highlights}"))
    table.insert(el.content, pandoc.RawBlock("latex", "\\end{highlights}"))
    return el
  end
end

-- Coloured marks of the tables: a span of class c-rqone .. c-rqfour (colours of the four research questions).
local RQ = { ["c-rqone"] = "107591", ["c-rqtwo"] = "00C0BF", ["c-rqthree"] = "00C0BF", ["c-rqfour"] = "F69A48" }
function Span(el)
  for _, class in ipairs(el.classes) do
    if RQ[class] and FORMAT:match("latex") then
      -- A filled circle drawn by TikZ, as the thesis does: the Heros font has no glyph for the bullet.
      if el.content[1] and pandoc.utils.stringify(el) == "●" then
        return pandoc.RawInline("latex", "\\tikz[baseline=-0.55ex]\\fill[color={rgb,255:red," .. tonumber(RQ[class]:sub(1,2),16) .. ";green," .. tonumber(RQ[class]:sub(3,4),16) .. ";blue," .. tonumber(RQ[class]:sub(5,6),16) .. "}] (0,0) circle (2.1pt);")
      end
      table.insert(el.content, 1, pandoc.RawInline("latex", "\\textcolor[HTML]{" .. RQ[class] .. "}{"))
      table.insert(el.content, pandoc.RawInline("latex", "}"))
      return el
    end
  end
end
