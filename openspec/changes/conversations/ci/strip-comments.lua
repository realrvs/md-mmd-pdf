-- strip-comments.lua
-- Удаляет blockquote, первая строка которых — "[!COMMENT]".
-- Требование: FR-003, NFR-SEC-002; TM-02.
-- Реализация: T-003.

local function is_comment_block(block)
  if block.t ~= "BlockQuote" then return false end
  local first = block.content and block.content[1]
  if not first or first.t ~= "Para" then return false end
  local first_inline = first.content and first.content[1]
  if not first_inline or first_inline.t ~= "Str" then return false end
  return first_inline.text == "[!COMMENT]"
end

function Pandoc(doc)
  local kept = {}
  for _, block in ipairs(doc.blocks) do
    if not is_comment_block(block) then
      table.insert(kept, block)
    end
  end
  doc.blocks = kept
  return doc
end