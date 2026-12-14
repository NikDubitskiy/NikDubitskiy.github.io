"""Bilingual illustrations for the home page."""


def materials(lang):
    def tr(ru, en):
        return ru if lang == 'ru' else en

    return f"""
    <div class="crystal">
      <div class="stage" hidden>
        <canvas aria-label="{tr('Модель решётки с атомами Sr и октаэдрами IrO₆','Model of Sr atoms and IrO₆ octahedra')}"></canvas>
        <div class="legend"><b>Ir</b> <b>O</b> <span style="margin-left:10px"><span aria-hidden="true" style="color:#56dcb0;margin-right:6px">●</span><strong>Sr</strong></span></div>
        <button class="spin" type="button" data-stop="{tr('Пауза','Pause')}" data-start="{tr('Вращать','Rotate')}"></button>
      </div>
      <div class="compare">
        <p>{tr('В центре каждого октаэдра находится атом иридия. Шесть атомов кислорода образуют его вершины. Какие из них общие у соседей?', 'Each octahedron has an iridium atom at its centre and six oxygen atoms at its corners. Which corners do neighbouring octahedra share?')}</p>
        <article><h3>SrIrO₃</h3><p>{tr('В перовскитной фазе все шесть вершин общие. Сеть продолжается в трёх направлениях. Этот материал — полуметалл.', 'In the perovskite phase all six corners are shared. The network extends in three dimensions. This material is a semimetal.')}</p></article>
        <article><h3>Sr₂IrO₄</h3><p>{tr('Общими остаются четыре вершины в плоскости слоя. Соседние слои разделены прослойками SrO. При низкой температуре это антиферромагнитный изолятор.', 'Only the four in-plane corners are shared. SrO separates the sheets. At low temperature this compound is an antiferromagnetic insulator.')}</p></article>
        <small hidden>{tr('Выберите формулу и поверните модель мышью или пальцем. Зелёным показан стронций. Наклоны и искажения октаэдров опущены.', 'Choose a formula and drag to rotate. Strontium is shown in green. Octahedral tilts and distortions are omitted.')}</small>
      </div>
    </div><script defer src="/assets/crystal.js?v=2"></script>
    <div class="bands">
      <h3>{tr('Зонная структура вблизи уровня Ферми','Band structure near the Fermi level')}</h3>
      <p>{tr('По горизонтали отмечены точки зоны Бриллюэна, по вертикали — энергия в эВ. Оранжевый пунктир соответствует уровню Ферми.', 'The horizontal axis follows a path through the Brillouin zone. Energy is in eV relative to the Fermi level, marked by the orange dashed line.')}</p>
      <div>
        <figure><h4>SrIrO₃</h4><img width="504" height="322" src="/assets/sriro3.svg" alt="SrIrO₃ · Γ–X–S–Y–Γ–Z–U–R–T–Z"><figcaption>{tr('Зоны пересекают уровень Ферми. В полуметалле есть и электронные, и дырочные карманы.', 'Bands cross the Fermi level. The semimetal hosts both electron and hole pockets.')}</figcaption></figure>
        <figure><h4>Sr₂IrO₄</h4><img width="504" height="322" src="/assets/sr2iro4.svg" alt="Sr₂IrO₄ · Γ–X–M–Γ"><figcaption>{tr('Между занятыми и свободными состояниями открывается энергетическая щель. В точке X вершина валентной зоны близка к нулю.', 'An energy gap separates occupied and unoccupied states. The valence band at X lies close to zero.')}</figcaption></figure>
      </div>
      <small>DFT + U<sub>eff</sub> + SOC · {tr('Графики восстановлены по координатам линий на','Plots digitised from')} <a href="https://arxiv.org/pdf/1806.07280#page=6">{tr('рис. 3','Fig. 3')} (c, a), P. Liu et al. ↗</a></small>
    </div>"""


def devices(lang, a):
    def tr(ru, en):
        return ru if lang == 'ru' else en

    return f"""
    <p class="section-intro">{tr('Как записать бит и как его прочитать? Две группы проверили разные способы в лаборатории при низких температурах.', 'How can we write a bit and read it back? Two groups tested different approaches in low-temperature laboratory experiments.')}</p>
    <div class="experiments">
      <article>
        <div><small>SrIrO₃ / SrRuO₃</small><h3>{tr('Запись током','Writing with current')}</h3></div>
        <div><p>{tr('В опыте Лю и соавторов у каждого слоя своя роль. Ток в SrIrO₃ создаёт поток спина через границу слоёв. Он передаёт угловой момент магнитному слою SrRuO₃ и может переключить его намагниченность.', 'In Liu and colleagues’ experiment each layer has a distinct role. A current in SrIrO₃ generates a spin current across the interface. It transfers angular momentum to magnetic SrRuO₃ and can reverse its magnetisation.')}</p>
        <p>{tr('Так можно управлять направлением намагниченности, которое кодирует бит в магнитной памяти.', 'This gives electrical control over the direction of magnetisation that encodes a bit in magnetic memory.')}</p>
        {a('https://www.nature.com/articles/s41565-019-0534-7','Liu et al. · Nature Nanotechnology (2019) ↗')}</div>
      </article>
      <article>
        <div><small>Sr₂IrO₄ / 1% Ga · 10 K</small><h3>{tr('Чтение по сопротивлению','Reading via resistance')}</h3></div>
        <div><p>{tr('Ван и соавторы заменили галлием 1 % атомов иридия. При 10 К они прикладывали магнитное поле в двух направлениях под углом 45° друг к другу, а затем выключали его.', 'Wang and colleagues replaced 1% of the iridium atoms with gallium. At 10 K they applied a magnetic field along either of two directions 45° apart, then removed it.')}</p>
        <p>{tr('При нулевом поле оставались два разных значения сопротивления. По сопротивлению образца можно было узнать, в каком направлении до этого действовало поле.', 'Two distinct resistance values persisted at zero field. Measuring the sample’s resistance revealed which field direction had been applied.')}</p>
        {a('https://www.nature.com/articles/s41467-019-10299-6','Wang et al. · Nature Communications (2019), Fig. 4 ↗')}</div>
      </article>
    </div>"""
