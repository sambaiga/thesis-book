-- MathJax has no [HTML] colour model, so on the web the equations show "Color model 'HTML' not defined".
-- It reads \textcolor{#RRGGBB}{...}, so the web edition is rewritten to that form. LaTeX keeps \textcolor[HTML]{RRGGBB}.
if not FORMAT:match("html") then return {} end

function Math(el)
  local text, n = el.text:gsub("\\textcolor%[HTML%]{(%x+)}", "\\textcolor{#%1}")
  if n > 0 then
    el.text = text
    return el
  end
end
