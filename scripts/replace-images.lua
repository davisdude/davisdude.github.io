if not quarto.doc.is_format("html") then
    return {}
end

local project_dir = quarto.project.directory
if not project_dir then
    error("This filter expects to run inside a Quarto project")
end

local input_file = quarto.doc.input_file
local relative_file = pandoc.path.make_relative(input_file, project_dir)
local relative_dir = pandoc.path.directory(relative_file)

local map_path = pandoc.path.join({project_dir, "images.json"})
local file = assert(io.open(map_path, "r"))
local map = quarto.json.decode(file:read("*a"))
file:close()

local function meta_string(key)
    local value = quarto.metadata.get(key)
    return value and pandoc.utils.stringify(value) or ""
end

function Image(img)
    local disabled = quarto.metadata.get("disable-replace-images") == true
    if disabled then
        return img
    end

    local image_url_prefix = pandoc.utils.stringify(quarto.metadata.get("image-url-prefix") or "")
    local key = pandoc.path.normalize(pandoc.path.join({image_url_prefix, relative_dir, img.src}))

    local hosted_url = map[key]
    if hosted_url then
        img.src = hosted_url
    else
        print("Unknown image " .. img.src)
    end
    return img
end
