"""Curated pillar content; publication date denotes this editorial release."""
PBR_SOURCE = 'https://pmc.ncbi.nlm.nih.gov/articles/PMC9033726/'
PBR_REVIEW = 'https://pmc.ncbi.nlm.nih.gov/articles/PMC9731602/'
MEASURE = 'https://pmc.ncbi.nlm.nih.gov/articles/PMC9368473/'

BIOTECH = '''
<p class="dek">Algae biotechnology uses algae to make products and to study how they grow. It covers pigments, oils, animal feed, wastewater treatment and live feed for shellfish. A useful result needs the right organism, the right growing conditions and careful measurements. A culture that grows well is not automatically safe or practical to use.</p>
<h2>What counts as algae biotechnology?</h2>
<p>The term covers studying photosynthetic cells, growing biomass, extracting compounds such as pigments and lipids, and using cultures in live-feed or environmental research. Microalgae are not one taxonomic group. <a href="/blog/spirulina-is-a-cyanobacterium">Spirulina is a cyanobacterium</a>, while <a href="/glossary#microalgae">Chlorella</a> is a eukaryotic green alga. The organism, its strain and the intended use decide which evidence is relevant.</p>
<p>Benner et al. review laboratory systems for studying phototrophic organisms and explain why experimental cultivation differs from full-scale production [1]. Chanquia et al. link reactor choices to cultivation and synthesis uses [2]. Both are published studies, not experiments done by Orr Biologicals.</p>
<h2>Four questions to ask about any algae project</h2>
<table><thead><tr><th>Question</th><th>Measurements that help</th><th>Start here</th></tr></thead><tbody>
<tr><td>Which organism fits the job?</td><td>Confirmed strain identity and the composition the use requires.</td><td><a href="/applications/">Application guides</a></td></tr>
<tr><td>What conditions does the culture need?</td><td>Light, temperature, water chemistry, gas exchange and biomass trends.</td><td><a href="/microalgae-cultivation/">Microalgae cultivation</a></td></tr>
<tr><td>How does the vessel change those conditions?</td><td>Light distribution, mixing, heat transfer and gas transfer.</td><td><a href="/photobioreactors/">Photobioreactor design</a></td></tr>
<tr><td>Which individual cells differ?</td><td>Imaging that keeps cell identity, and traits checked by an independent test.</td><td><a href="/blog/single-cell-microalgae-microfluidics">Single-cell microalgae methods</a></td></tr>
</tbody></table>
<h2>What algae are used for</h2>
<p><a href="/applications/phytoplankton-for-bivalves/">Live feed for shellfish hatcheries</a> depends on cell size, digestibility and the animal's life stage. <a href="/algae-biotechnology/">Pigments and lipids</a> need a suitable strain and an extraction or measurement method. The colour of an image does not measure compound concentration. <a href="/applications/phytoplankton-for-bivalves/">Food-web uses</a> depend on algae passing through other organisms, not on algae growth alone.</p>
<p>Environmental and carbon-related uses need a clearly defined boundary for the calculation. Carbon taken up during growth does not on its own prove lasting carbon removal, a net climate benefit or safe use of biomass that was exposed to contaminants. Energy use, nutrients, harvest losses and downstream handling all count in the assessment.</p>
<h2>Algaephyte and Cyanoflow work at different scales</h2>
<p><a href="/algaephyte/">Algaephyte</a> is a cultivation research concept: sensors, growth models and proposed control with fixed limits at the scale of a whole culture. <a href="/cyanoflow">Cyanoflow</a> is a single-cell research concept: compartments, microscopy, tracking and description of candidate cells. Both use computer vision, but they answer different questions and are not one product.</p>
<p>Neither system has validated hardware performance on this site. The <a href="/research/">research methods page</a> explains the difference between a statement from a published paper, a proposed design, an educational simulation and a measured result.</p>
<h2>How to check a biotechnology claim</h2>
<ol><li>Name the organism, strain, cultivation mode and conditions.</li><li>Separate measured biomass from optical or image-based estimates.</li><li>Check that comparisons use the same units, time window and system boundary.</li><li>Look for independent biological replicates, controls and stated exclusions.</li><li>Check whether the result is about a culture, a recovered cell or a later test.</li></ol>
<p>These questions stop a species description, a simulation or a laboratory observation from being read as a working plant, a food-safety guarantee or a production promise.</p>
<h2>Sources and next reading</h2>
<ol><li><a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC9033726/">Benner et al. (2022), Lab-scale photobioreactor systems: principles, applications, and scalability</a>. DOI: 10.1007/s00449-022-02711-1.</li><li><a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC9731602/">Chanquia et al. (2021 online; 2022 issue), Photobioreactors for cultivation and synthesis: specifications, challenges, and perspectives</a>. DOI: 10.1002/elsc.202100070.</li></ol>
<p>Next: <a href="/microalgae-cultivation/">how cultivation inputs work</a>, <a href="/applications/">choose an application</a>, or look up a term in the <a href="/glossary">glossary</a>.</p>
'''

CULTIVATION = '''
<p class="dek">Microalgae cultivation means keeping a known organism alive under conditions that support the process you want to study. Light, temperature, nutrients, carbon supply, mixing and gas exchange all interact. No single recipe or set of settings fits every species, strain and vessel.</p>
<h2>Where to start</h2>
<p><strong>Conditions.</strong> Light, carbon, nutrients, mixing, gas exchange, and how to measure each one, in the sections below. <strong>Systems.</strong> Vessel shape and transport are covered in <a href="/photobioreactors/">photobioreactors</a>, with a visual <a href="/algae-growth/">algae growth field guide</a> for the growth curve. <strong>Tools for a whole culture.</strong> <a href="/algaephyte/">Algaephyte</a> proposes sensors, a growth model and control with fixed limits at the scale of a whole culture. <strong>Organisms.</strong> Confirm strain identity first. The <a href="/articles/">articles</a> cover Spirulina, Chlorella and live-feed species.</p>
<h2>Start with the organism and the goal</h2>
<p>Choose a documented culture and a measurable goal before you choose equipment. A <a href="/blog/how-to-start-home-spirulina-culture">Spirulina/Arthrospira culture</a> and a marine <a href="/applications/phytoplankton-for-bivalves/species-selection/">Isochrysis or Tisochrysis culture</a> cannot be swapped for each other. Use the <a href="/applications/phytoplankton-for-bivalves/">starter-culture guide</a> for planning and the <a href="/microalgae-cultivation/">setup guide</a> for a general workflow.</p>
<p>Write down the strain and its source, the medium, the vessel, the light schedule, the sampling method and what counts as success. Do not culture unknown environmental organisms without suitable containment and institutional approval. How a culture looks does not confirm its identity or that it is safe to eat.</p>
<h2>How growing conditions interact</h2>
<table><thead><tr><th>Input</th><th>What it changes</th><th>What it does not prove</th><th>Further reading</th></tr></thead><tbody>
<tr><td>Light</td><td>Available energy, self-shading and previous light exposure.</td><td>Light at the vessel wall is not the light every cell receives.</td><td><a href="/blog/light-temperature-mixing">Light, temperature and mixing</a></td></tr>
<tr><td>Temperature</td><td>Growth rate and gas solubility.</td><td>A published optimum for one strain does not apply to yours.</td><td><a href="/blog/winter-home-growing-warmth">Growing in cold weather</a></td></tr>
<tr><td>Nutrients</td><td>Biomass and cell composition.</td><td>More nutrient does not always mean more useful growth.</td><td><a href="/blog/zarrouk-medium-and-nutrients">Spirulina medium and nutrients</a></td></tr>
<tr><td>Carbon and pH</td><td>Carbonate chemistry and dissolved inorganic carbon.</td><td>pH alone does not measure the carbon available.</td><td><a href="/blog/alkalinity-as-a-control-variable">Alkalinity versus pH</a></td></tr>
<tr><td>Mixing and gas exchange</td><td>Cell exposure to light, carbon transfer and oxygen removal.</td><td>More bubbling is not always better.</td><td><a href="/photobioreactors/">Photobioreactor transport</a></td></tr>
</tbody></table>
<p>The reactor review by Benner et al. explains why light attenuation and transport make it hard to compare vessels [1]. A setpoint belongs to one defined experiment, not to a species in general.</p>
<h2>Monitoring: optical density is an estimate</h2>
<p>Optical density measures how much light passes through a sample. It depends on wavelength, path length, the blank and the concentration. Changes in pigment and in scattering also change the reading. Converting a reading to biomass needs a calibration that fits the organism, instrument and conditions. Direct biomass or cell counts answer different questions [2].</p>
<p>Read <a href="/blog/six-culture-signals-main-senses">the proposed six sensor channels</a> and <a href="/blog/dissolved-oxygen-stress-signal">how to read dissolved oxygen</a>. Record the calibration, dilution and time with each reading. Interpret dissolved oxygen concentration or percent saturation together with temperature and water chemistry.</p>
<h2>Contamination and culture failure</h2>
<p>A change in appearance, drifting readings or stalled growth are reasons to investigate, not a diagnosis by themselves. Read <a href="/blog/troubleshooting-contamination-crashes">how to prevent contamination</a> and <a href="/blog/troubleshooting-contamination-crashes">how Spirulina cultures fail</a>. High pH affects which organisms can compete, but it does not prove a culture is free of contamination or safe to eat.</p>
<p>Keep records of failed runs and possible measurement errors. Do not use an image classifier to certify food safety. If identity or safety is uncertain, do not eat the culture. The <a href="/disclaimer">safety disclaimer</a> explains the limits of this educational site.</p>
<h2>Batch, continuous operation and scale</h2>
<p>In a batch run, biomass, nutrients and light penetration change over time. Continuous or semi-continuous operation raises new questions about feeding, removal and how long cells stay in the vessel. The cultivation mode changes what a growth rate or yield means. A larger vessel has different geometry and transport, so a result from a small vessel does not prove the larger one will perform the same way [1].</p>
<p>Use <a href="/photobioreactors/">the scale-up guide</a> for planning questions and <a href="/blog/harvesting-and-using-fresh-spirulina">harvest notes</a> for educational context. Neither page gives a tested rule for eating the culture.</p>
<h2>Models and automation</h2>
<p><a href="/algaephyte/">Algaephyte</a> proposes combining readings with a growth model and suggested changes within fixed limits. Calibration error, missing readings and a poor model can still produce misleading suggestions. A useful model must be tested against observations it was not fitted to. The <a href="/algaephyte/#chamber-controls">interactive cultivation model</a> shows general relationships, not measured performance.</p>
<h2>Sources and next reading</h2>
<ol><li><a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC9033726/">Benner et al. (2022), Lab-scale photobioreactor systems</a>. Reactor choice, light distribution and scale-up limits.</li><li><a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC9368473/">Schagerl et al. (2022), Estimating biomass and vitality of microalgae</a>. DOI: 10.3390/cells11152455. Measurement choices and optical limits.</li></ol>
<p>Next: <a href="/photobioreactors/">choose a reactor around the measurement question</a>, compare <a href="/applications/">application guides</a>, start at home with <a href="/articles/grow-live-phytoplankton-at-home">how to grow live phytoplankton</a> and <a href="/articles/algae-media-and-salt-mixes">salt and media</a>, or read <a href="/research/">how we label evidence and methods</a>.</p>
'''

REACTORS = '''
<p class="dek">A photobioreactor is a cultivation system that supplies light to photosynthetic organisms while controlling their environment. Its design has to balance light delivery, mixing, gas exchange, temperature and cleaning. No single reactor type is best for every strain or research question.</p>
<h2>How a photobioreactor works</h2>
<p>Light supplies energy. The culture medium supplies nutrients and inorganic carbon. Cells absorb and scatter light, so the light they receive changes with cell density and the distance the light travels through the culture. Mixing moves cells and spreads dissolved substances. Gas transfer can add carbon dioxide and remove the oxygen made by photosynthesis. Heat and build-up on surfaces change conditions too [1, 2].</p>
<p>Because these effects depend on each other, a light reading at the wall or a pump setting alone cannot describe a reactor. Start with <a href="/microalgae-cultivation/">cultivation requirements</a> and decide which variables the experiment must hold steady or change on purpose.</p>
<h2>Open ponds and closed vessels</h2>
<p>Open ponds expose the culture to the outdoors and can suit some organisms and production settings. Closed systems offer more options for containment and control, but they add construction, cleaning and running costs. A closed vessel is not automatically axenic, contamination-proof or cheaper per unit of product. Benner et al. and the Oklahoma State University guide discuss these trade-offs [1, 3].</p>
<h2>Common reactor types</h2>
<table><thead><tr><th>Type</th><th>Reason to consider it</th><th>Main limitation</th></tr></thead><tbody>
<tr><td>Illuminated flask</td><td>Simple small batches for observation.</td><td>Control and gas transfer may not match a larger reactor.</td></tr>
<tr><td>Bubble column or airlift</td><td>Circulation driven by gas, with a view of the culture.</td><td>Column width changes the light path. Bubbles can affect cells and measurements.</td></tr>
<tr><td>Flat panel</td><td>Short light path and a large lit surface.</td><td>Heat removal, fouling, mixing and adding panels need testing.</td></tr>
<tr><td>Tubular loop</td><td>Lit culture volume spread through tubes.</td><td>Flow, gas removal and light and temperature differences along the loop need attention.</td></tr>
<tr><td>Illuminated stirred tank</td><td>Set mixing and controlled experimental conditions.</td><td>Light geometry and shear may limit what it can be used for.</td></tr>
</tbody></table>
<p>This table is a qualitative summary from reactor reviews [1, 2]. It does not compare yield, cost or energy efficiency measured by Orr Biologicals.</p>
<h2>Light and self-shading</h2>
<p>Light striking the outside of a vessel is not the same as the light reaching cells inside a dense culture. Path length, cell concentration and pigments all matter. Light can be too strong near the surface while cells deeper in are short of light. Read <a href="/blog/light-temperature-mixing">light and mixing</a> and <a href="/blog/digital-twin-droop-steele-model">Droop, Steele and light attenuation</a>. A simple Beer–Lambert model may not capture all scattering and geometry effects.</p>
<h2>Mixing, carbon supply and oxygen removal</h2>
<p>Measure how the reactor moves gas and liquid. Do not infer it from bubbles alone. Gas exchange and circulation affect carbon supply, dissolved oxygen and how often cells move between light and dark. Pumps and aeration can add shear, bubbles and foam. What a culture can tolerate depends on the organism and the setup [2, 3].</p>
<p><a href="/blog/dissolved-oxygen-stress-signal">Dissolved-oxygen monitoring</a> and <a href="/blog/alkalinity-as-a-control-variable">carbonate chemistry</a> provide different evidence. A pH change alone does not measure gas transfer.</p>
<h2>Sensors and contamination monitoring</h2>
<p>Temperature, pH, light, optical density, dissolved oxygen and conductivity can support monitoring when calibration and context are recorded. <a href="/blog/six-culture-signals-main-senses">The proposed Algaephyte sensor set</a> is a design, not a tested instrument. Cameras can show cell shape or debris, but <a href="/blog/vision-contamination-detection">computer vision cannot confirm identity or food safety</a>.</p>
<h2>Digital twins and control limits</h2>
<p>A model can compare hypotheses or proposed changes, but agreement with a model does not prove an action is safe. <a href="/algaephyte/">Algaephyte's design</a> separates measurement, prediction, suggestions and independent hardware limits. <a href="/blog/bounded-autonomy-safe-ai-proposals">Automated suggestions with fixed limits</a> must also handle stale data and missing components.</p>
<p>Before you apply a lab result to a larger vessel, record the reactor, organism, operating mode, measurement methods and failure cases. Scale-up changes geometry, which changes transfer and light exposure. See <a href="/photobioreactors/">scale-up planning</a>. To build a small bench reactor first, read <a href="/articles/photobioreactor-on-a-budget">how to start a photobioreactor on a budget</a>.</p>
<h2>Sources</h2>
<ol><li><a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC9033726/">Benner et al. (2022), Lab-scale photobioreactor systems: principles, applications, and scalability</a>. DOI: 10.1007/s00449-022-02711-1.</li><li><a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC9731602/">Chanquia et al., Photobioreactors for cultivation and synthesis</a>. DOI: 10.1002/elsc.202100070 (2021 online; 2022 issue).</li><li><a href="https://extension.okstate.edu/fact-sheets/photobioreactor-design-for-algal-biomass-production">Dunford (2015), Photobioreactor design for algal biomass production</a>. Oklahoma State University Extension, FAPC-192.</li></ol>
<p>Next: <a href="/microalgae-cultivation/">link reactor design to cultivation inputs</a> or read <a href="/research/">how we label evidence and methods</a>. This explainer is not a construction guide for electrical systems, pressure systems or food production.</p>
'''

ALGAEPHYTE = '''
<p class="dek">Algaephyte is a proposed algae cultivation monitor. It combines sensors, a camera and a growth model to show how conditions in a culture change. It is a research concept in development. No working device, validated reactor or finished product exists.</p>
<h2>What Algaephyte would do</h2>
<p>The question is whether recorded readings and a calibrated model can help a grower understand changing conditions without giving an AI model free control of pumps and valves. <a href="/cyanoflow">Cyanoflow</a>, by contrast, is a proposed workflow for single cells. Algaephyte looks at the whole culture: water chemistry, light, mixing and gas exchange.</p>
<p><a href="/microalgae-cultivation/">Microalgae cultivation fundamentals</a> explain the biology, and <a href="/photobioreactors/">photobioreactor design</a> explains why vessel shape and transport matter. The hardware and software proposals on <a href="/algaephyte/">the project overview on the home page</a> still need to be built, calibrated and tested for faults.</p>
<h2>Sensors measure different things</h2>
<p>The proposed inputs are pH, temperature, light at the vessel wall, optical density, dissolved oxygen and conductivity. Each one can be wrong or unclear. An optical-density reading depends on wavelength, path length, organism and conditions. A camera measures image features, not chemical composition [1].</p>
<p>Read <a href="/blog/six-culture-signals-main-senses">the proposed six sensor channels</a>, <a href="/blog/dissolved-oxygen-stress-signal">how to read dissolved oxygen</a> and <a href="/blog/alkalinity-as-a-control-variable">alkalinity and carbon chemistry</a>. Record how a measurement was made before claiming an instrument detects a biological change.</p>
<h2>The growth model needs out-of-sample tests</h2>
<p>Possible model parts include nutrient-quota growth, light-response curves and light attenuation. Including them does not prove the parameters are right or that the forecast is useful. A <a href="/blog/digital-twins-biological-cultivation">digital twin</a> must stay tied to real readings. <a href="/blog/digital-twin-droop-steele-model">Droop and Steele notes</a> explain some of the assumptions.</p>
<p>Test predictions on runs or time periods left out of the fit, record the errors and state when the model should refuse to forecast. The <a href="/algaephyte/#chamber-controls">example model</a> is an educational tool. Its output is not measured reactor yield.</p>
<h2>Cameras and local image analysis</h2>
<p>A camera running a local model could add another source of evidence, but bubbles, debris, focus and unseen organisms can all cause errors. The <a href="/blog/vision-contamination-detection">limits of computer vision</a> and <a href="/blog/edge-ai-biological-systems">edge-AI trade-offs</a> are part of the design context. No accuracy, speed, power use or contamination-detection result has been established for a built Algaephyte device.</p>
<h2>Who can switch the pump</h2>
<p>The proposed design separates fixed software limits, model checks and an independent limit in the controller on each actuator. Optional AI suggestions must never bypass these limits. <a href="/blog/control-loop-architecture">The control-loop design</a> and <a href="/blog/bounded-autonomy-safe-ai-proposals">AI suggestions with fixed limits</a> describe intended behaviour. They are not safety certification.</p>
<table><thead><tr><th>Condition</th><th>Required design response to test</th></tr></thead><tbody>
<tr><td>Stale or implausible sensor reading</td><td>Reject actions that depend on it; show the uncertainty to the operator.</td></tr>
<tr><td>Malformed AI suggestion</td><td>Reject missing units or values outside rate or mass limits instead of guessing.</td></tr>
<tr><td>Lost network or optional model</td><td>Do not depend on the missing part for permission to move an actuator.</td></tr>
<tr><td>Command and output disagree</td><td>Use independently tested watchdogs, clamps and physical stops.</td></tr>
</tbody></table>
<p>These are requirements for future tests. A clear diagram or several software checks does not prove independent physical protection.</p>
<h2>Status and next tests</h2>
<p>The next priorities are sensor calibration, fitting the model, runs that compare predictions with observations, and fault injection. Any future performance report should state the strain, medium, reactor shape, energy inputs, replicates, exclusions and failed runs. A proposed network for sharing model parameters also needs privacy and compatibility tests. Read <a href="/blog/federated-learning-network">the network design</a>.</p>
<p>The site is not offering a finished reactor, a validated deployment, a proven cultivation gain or a food-safety claim. <a href="/research/">Research status and methods</a> explains the labels used here, and <a href="/disclaimer">the scientific disclaimer</a> sets the safety scope.</p>
<h2>Sources and next steps</h2>
<p>[1] <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC9368473/">Schagerl et al. (2022), Estimating biomass and vitality of microalgae</a> supports the discussion of what optical readings can show. For vessel choice, see <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC9033726/">Benner et al. (2022), lab-scale photobioreactors</a>. Neither paper validates Orr Biologicals hardware.</p>
<p>Next: see <a href="/algaephyte/">the proposed control loop</a>, try <a href="/algaephyte/#chamber-controls">the model interface</a>, read <a href="/articles/what-is-algaephyte">what Algaephyte is and why open-source monitoring matters</a>, or <a href="/company#contact">ask a research question</a>.</p>
'''

TOPICS = [
('algae-biotechnology/index.html', 'Algae Biotechnology: Organisms, Uses and Limits | Orr Biologicals', 'What algae biotechnology covers: choosing an organism, growing it, measuring it and using it for feed, pigments or research. Includes limits and sources.', BIOTECH, False),
('microalgae-cultivation/index.html', 'Microalgae Cultivation: Light and Monitoring | Orr Biologicals', 'How light, temperature, nutrients, carbon, mixing and monitoring interact when you grow microalgae. Includes measurement limits and species guides.', CULTIVATION, False),
('photobioreactors/index.html', 'Photobioreactors: Types, Light and Mixing | Orr Biologicals', 'How photobioreactors work: open ponds and closed vessels, common reactor types, light and self-shading, mixing, sensors and scale-up limits, with sources.', REACTORS, False),
('algaephyte/index.html', 'Algaephyte: Proposed Algae Cultivation Monitor | Orr Biologicals', 'Algaephyte is a research concept for monitoring algae cultures with sensors, a growth model and cameras. Read the design, its limits and the tests it still needs.', ALGAEPHYTE, False),
]
H1 = {
'algae-biotechnology/index.html': 'Algae biotechnology: organisms, cultivation and uses',
'microalgae-cultivation/index.html': 'Microalgae cultivation: conditions and monitoring',
'photobioreactors/index.html': 'Photobioreactors: types, light, mixing and sensors',
'algaephyte/index.html': 'Algaephyte: a proposed algae cultivation monitor',
}
