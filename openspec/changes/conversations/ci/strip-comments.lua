-- strip-comments.lua
-- Удаляет blockquote-блоки с маркером [!COMMENT] при final-сборке.
-- Требование: FR-003, NFR-SEC-002; TM-02.
-- Реализация: T-003.

--- Проверяет, является ли блок blockquote блоком комментария.
--- Комментарии имеют вид:
---   > [!COMMENT] Автор, 2024-06-10
---   > Текст комментария.
---   >
---   > Статус: открыт|решён
local function is_comment_block(block)
  if block.t ~= "BlockQuote" then
    return false
  end

  local content = block.content
  if not content or #content == 0 then
    return false
  end

  -- Первый элемент — Para, проверяем первый Str
  local first = content[1]
  if not first or first.t ~= "Para" then
    return false
  end

  local first_inline = first.content and first.content[1]
  if not first_inline or first_inline.t ~= "Str" then
    return false
  end

  return first_inline.text == "[!COMMENT]"
end

--- Основная функция Pandoc: фильтрует блоки документа.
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
