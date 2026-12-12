# Источники методик

Ссылки ведут к описаниям отдельных приёмов. Для работы «Мастерской 3D» устанавливать эти навыки не требуется. Все скрипты в папке `scripts` написаны для этого пакета самостоятельно. Код из перечисленных репозиториев в комплект не копировался.

## Сопоставление с фотографией

| Источник | Что пригодилось в [работе с референсом](matching.md) |
|---|---|
| [1Pio · Blender Workbench](https://github.com/1Pio/blender-workbench) | Сравнивать контуры и проекции внутренних ориентиров по отдельным участкам. Проверять, объясняется ли расхождение положением камеры. |
| [majidmanzarpour · Blender Image to 3D](https://github.com/majidmanzarpour/blender-game-skills/blob/main/skills/blender-image-to-3d/SKILL.md) | Фиксировать камеру, сравнивать силуэт и профиль ширины до детализации, отмечать восстановленные по предположению участки. |
| [colinurbs · Reference Modeling](https://github.com/colinurbs/claude-modeling-skills/blob/main/skills/reference-modeling/SKILL.md) | Проверять, как меняется глубина поперечных сечений. После исправления одного вида повторно сверять остальные. |

## Конструкция и сетка

| Источник | Что пригодилось в [построении формы](modeling.md) |
|---|---|
| [Scenario Labs · Hard Surface](https://github.com/scenario-labs/skills/blob/main/skills/dcc/blender/scenario-blender-hard-surface/SKILL.md) | Искать причину исчезновения фаски после выреза, проверять короткие рёбра и заломы блика. |
| [Rwijngaarden · Hard-Surface Modeling](https://github.com/Rwijngaarden/blender_skills/blob/main/skills/blender-hardsurface-modeling/SKILL.md) | Учитывать масштаб объекта при выборе ширины фаски, согласовывать порядок вычитания, скругления и обработки нормалей. |
| [Rwijngaarden · Retopology & UVs](https://github.com/Rwijngaarden/blender_skills/blob/main/skills/blender-retopology-uv/SKILL.md) | Направлять петли сетки с учётом сгиба, выбирать малозаметные места для швов и выдерживать отступы между UV-островами. |

## Органика и движение

| Источник | Что пригодилось в [работе с органикой и персонажами](organic.md) |
|---|---|
| [Scenario Labs · Sculpting](https://github.com/scenario-labs/skills/blob/main/skills/dcc/blender/scenario-blender-sculpting/SKILL.md) | Намечать скулы и челюсть локальными плоскостями. Оценивать крупные формы на матовом рендере перед добавлением мелких складок. |
| [EL4CTEO · Sculpting](https://github.com/EL4CTEO/blender-skills/blob/main/skills/blender-sculpting/SKILL.md) | Подбирать способ перестроения сетки под масштаб деталей, учитывать ограничения интерактивных кистей в фоновом процессе. |
| [ifBars · Blender Character Workflow](https://github.com/ifBars/blender-agent-studio/blob/main/plugins/blender-agent-studio/skills/blender-character-workflow/SKILL.md) | Проверять посадку одежды и аксессуаров, сохранение объёма при сгибе и скручивании. Повторять характерные позы после экспорта. |
| [nicksonthc · Procedural Vegetation](https://github.com/nicksonthc/ghibli-threejs/blob/main/skills/threejs-procedural-vegetation/SKILL.md) | Размещать растительность группами, упрощать дальнюю листву и проверять тени от вырезанных по альфа-каналу листьев. |

## Материалы и освещение

| Источник | Что пригодилось для [поверхности, UV и света](surface.md) |
|---|---|
| [Scenario Labs · Texturing and Shading](https://github.com/scenario-labs/skills/blob/main/skills/dcc/blender/scenario-blender-texturing-shading/SKILL.md) | Разделять основной материал и поверхностные изменения. Подбирать масштаб масок под размер следов износа. |
| [EL4CTEO · Physically Based Materials](https://github.com/EL4CTEO/blender-skills/blob/main/skills/blender-pbr-materials/SKILL.md) | Различать цветовые карты и линейные данные, проверять каналы ORM и ориентацию карты нормалей. |
| [Scenario Labs · UV Unwrapping and Baking](https://github.com/scenario-labs/skills/blob/main/skills/dcc/blender/scenario-blender-uv-baking/SKILL.md) | Сверять плотность текстуры и искажения на тестовой сетке, настраивать оболочку захвата при переносе рельефа. |
| [Scenario Labs · Lighting and Rendering](https://github.com/scenario-labs/skills/blob/main/skills/dcc/blender/scenario-blender-lighting-rendering/SKILL.md) | При фиксированной камере последовательно выставлять рисующий, заполняющий и контровой свет, затем оценивать тон и читаемость силуэта. |

## Проверка и экспорт

| Источник | Что пригодилось для [проверки и выпуска](delivery.md) |
|---|---|
| [Rwijngaarden · Asset QA](https://github.com/Rwijngaarden/blender_skills/blob/main/skills/blender-asset-qa/SKILL.md) | Совмещать осмотр с нескольких сторон с проверкой нормалей, вырожденных граней, открытых краёв и оторванных деталей. |
| [nicksonthc · Blender to GLB for Three.js](https://github.com/nicksonthc/ghibli-threejs/blob/main/skills/threejs-blender-glb-pipeline/SKILL.md) | Согласовывать оси, единицы и точки крепления. Проверять габариты, UV и родительские преобразования в веб-сцене. |
| [Руководство Blender · glTF 2.0](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html) | Сверять поддерживаемые схемы материалов и упаковку каналов. Учитывать разделение вершин на UV-швах и резких гранях при экспорте. |
