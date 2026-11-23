# KNIME_metanodes
KNIME_metanodes repository contains metanodes for [KNIME](https://www.knime.com/) analytics platform for various tasks like data processing, visualization and evaluation.

## Metanodes preparation guidelines
We make the KNIME metanodes with the following guidelines in mind:
- metanodes should be easy to be used also by the user with no programming/scripting skills
- metanodes are made to be generally applicable to almost any wide format data table
- metanodes aim to make more complicated operations in KNIME easier and reproducible together with the KNIME workflows
- metanodes utilize open-source tools and programs (their list should be mentioned in the metanode description) 
- utilize in-build KNIME nodes where possible
- metanodes should be documented
  - metanode description should contains purpose, used tools and libraries
  - purpose of individual nodes used inside the metanode should be clear
  - documented code
  - documentation should be done in a way to make it clear how metanodes works 'under the hood' to also less experienced but interested users and to make them easily modifiable and or reusable
- metanodes should be usable stand-alone (expect extra programs and libraries 
mentioned in the description)
  - i.e. all scripts needed for data processing should be embedded in the metanode
  - this should make them reproducible in standardized environment like docker 
  container running KNIME (e.g. [KNIME_docker_vnc](https://github.com/OmicsWorkflows/KNIME_docker_vnc))

## How to use the metanodes in KNIME workflows

The metanodes may need extra KNIME extensions and or e.g. python or R libraries to work properly. You can use the metanodes within dedicated docker container running KNIME ([KNIME_docker_vnc](https://github.com/OmicsWorkflows/KNIME_docker_vnc), link to the docker images: https://hub.docker.com/r/cfprot/knime/) that has all necessary extensions already installed. 

You can use the metanodes in your local KNIME installation as well, please, consult the metanode description in KNIME for the list of extra KNIME extensions and or libraries needed and install them prior the metanode usage. 

To use the metanodes in your KNIME workflow follow these steps:
1) download '_Metanodes templates' folder (or individual metanode's folder)
2) move metanode(s) copy into your KNIME workspace folder (e.g. 'D:\knime-workspace\' on Windows or '/home/user/knime-workspace' on linux)
3) start KNIME; in case the KNIME is already running, refresh the KNIME workspace to refresh the workspace content (right click on the workspace in the KNIME Explorer sub-window and select Refresh)
4) drag and drop selected metanode into your KNIME workflow
5) connect the preceding nodes to the metanode input ports
6) double click on the metanode to get form window
7) adjust the metanode's setting (to make the individual settings adjustable, make sure the "Change" check box on the left side is checked)
8) run the metanode
9) check the metanode outcome, reset if needed 

## General metanodes features
- metanodes are versioned individually
   - versioning is done based on https://semver.org/

## List of used programs and extensions and the respective licences

Metanodes are made within docker container running KNIME accessible via VNC (https://github.com/OmicsWorkflows/KNIME_docker_vnc). The current version of the docker environment contains the following list of programs. Version numbers and the licenses might differ based on your local installation. Please inspect your local installation and contact us if you can not locate your local version and or license terms associated to the used metanode(s). Some applications may be provided to the metanodes separately, these are mentioned in Other applications section.  

#### Programs

- [KNIME](https://www.knime.com/)
  - The KNIME nodes consists of the following GNU GPL 3.0 License. Licence terms are available here: https://www.knime.com/downloads/full-license
- [Python](https://www.python.org/)
  - The Python consists of the following Python 3 License. Licence terms are available here: https://docs.python.org/3/license.html
- [R](https://www.r-project.org/)
  - The R consists of the following GNU General Public Licences. Licence terms are available here: https://www.r-project.org/Licenses/

#### KNIME extensions on top of the standard KNIME Analytics Platform installation

- KNIME Expressions
- KNIME Extension for Big Data File Formats
- KNIME Image Processing
- KNIME Interactive R Statistics Integration
- KNIME Python 2 Integration (legacy)
- KNIME Python Integration
- KNIME Report Designer (BIRT)
- KNIME Testing Framework UI
- [OpenMS](http://www.openms.de/)
    - The OpenMS extension was released under the BSD/3clause license. Licence terms are available here: https://opensource.org/licenses/BSD-3-Clause
- [PIA](https://github.com/mpc-bioinformatics/pia)
    - The PIA extension was released under the BSD/3clause license. Licence terms are available here: https://opensource.org/licenses/BSD-3-Clause
- [Vernalis KNIME nodes](https://www.knime.com/book/vernalis-cheminformatics-nodes)
    - The Vernalis extension was released under the General Public License (GPL), version 3 license. Licence terms are available here: https://www.knime.com/sites/default/files/inline-images/gplv3.txt

#### Python 3 packages (alphabetical order)
- the following list is not complete, mentions only selected packages without their dependencies etc.
- please see the requirements.txt file for the given KNIME docker environment version for more details and concrete versions
- [dash](https://github.com/plotly/dash)
    - The dash package was released under the MIT license. Licence terms are available here: https://github.com/plotly/dash/blob/master/LICENSE
- [dash-bio](https://github.com/plotly/dash-bio)
    - The dash-bio package was released under the MIT license. Licence terms are available here: https://github.com/plotly/dash-bio/blob/master/LICENSE
- [matplotlib](https://matplotlib.org/)
    - The matplotlib package was released under the Python Software Foundation License (BSD compatible). Licence terms are available here: https://matplotlib.org/users/license.html
- [numpy](http://www.numpy.org/)
    - The numpy package was released under the BSD/3clause license. Licence terms are available here: https://opensource.org/licenses/BSD-3-Clause
- [pandas](https://pandas.pydata.org/)
    - The pandas package was released under the BSD/3clause license. Licence terms are available here: https://opensource.org/licenses/BSD-3-Clause
- [peptides](https://github.com/althonos/peptides.py)
    - The peptides package was released under the General Public License (GPL), version 3 license. Licence terms are available here: https://github.com/althonos/peptides.py/blob/main/COPYING
- [scipy](https://www.scipy.org/)
    - The scipy package was released under the BSD/3clause license. Licence terms are available here: https://opensource.org/licenses/BSD-3-Clause
- [seaborn](https://seaborn.pydata.org/)
    - The seaborn package was released under the BSD/3clause license. Licence terms are available here: https://opensource.org/licenses/BSD-3-Clause
- [statsmodels](https://www.statsmodels.org/stable/index.html)
    - The statsmodels package was released under the BSD/3clause license. Licence terms are available here: https://opensource.org/licenses/BSD-3-Clause

#### R libraries (alphabetical order)
- the following list is not complete, mentions only selected packages without their dependencies etc.

- [Biobase](https://bioconductor.org/packages/release/bioc/html/Biobase.html)
    - The Biobase package was released under the Artistic-2.0 license. Licence terms are available here: https://opensource.org/licenses/Artistic-2.0
- [BiocManager](https://cran.r-project.org/web/packages/BiocManager/index.html)
    - The BiocManager package was released under the Artistic-2.0 license. Licence terms are available here: https://opensource.org/licenses/Artistic-2.0
- [class](https://cran.r-project.org/web/packages/class/index.html)
    - The class package was released under the General Public License (GPL), version 3 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-3
- [clusterProfiler](https://bioconductor.org/packages/release/bioc/html/clusterProfiler.html)
    - The clusterProfiler package was released under the Artistic-2.0 license. Licence terms are available here: https://opensource.org/licenses/Artistic-2.0
- [ComplexHeatmap](https://bioconductor.org/packages/release/bioc/html/ComplexHeatmap.html)
    - The ComplexHeatmap package was released under the MIT license and License file. Licence terms are available here: https://cran.r-project.org/web/licenses/MIT and https://github.com/jokergoo/ComplexHeatmap/blob/master/LICENSE
- [ComplexUpset](https://cran.r-project.org/web/packages/ComplexUpset/index.html)
    - The ComplexHeatmap package was released under the MIT license and License file. Licence terms are available here: https://cran.r-project.org/web/licenses/MIT and https://cran.r-project.org/web/packages/ComplexUpset/LICENSE
- [compositions](https://cran.r-project.org/web/packages/compositions/index.html)
    - The compositions package was released under the General Public License (GPL), version 3 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-3
- [corpcor](https://cran.r-project.org/web/packages/corpcor/index.html)
    - The corpcor package was released under the General Public License (GPL), version 3 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-3
- [DEqMS](https://bioconductor.org/packages/release/bioc/html/DEqMS.html)
    - The DEqMS package was released under the LGPL license. Licence terms are available here: https://www.gnu.org/licenses/lgpl-3.0.html#license-text
- [devtools](https://cran.r-project.org/web/packages/devtools/index.html)
    - The devtools package was released under the MIT license. Licence terms are available here: https://cran.r-project.org/web/licenses/MIT and here: https://cran.r-project.org/web/packages/devtools/LICENSE
- [factoextra](https://cran.r-project.org/web/packages/factoextra/index.html)
    - The factoextra package was released under the General Public License (GPL), version 2 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-2
- [FactoMineR](https://cran.r-project.org/web/packages/FactoMineR/index.html)
    - The FactoMineR package was released under the General Public License (GPL), version 3 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-3
- [ggpubr](https://cran.r-project.org/web/packages/ggpubr/index.html)
    - The ggpubr package was released under the General Public License (GPL), version 3 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-3
- [gplots](https://cran.r-project.org/web/packages/gplots/index.html)
    - The gplots package was released under the General Public License (GPL), version 2 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-2
- [gprofiler2](https://cran.r-project.org/web/packages/gprofiler2/index.html)
    - The gprofiler2 package was released under the General Public License (GPL), version 3 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-3
- [Hotelling](https://cran.r-project.org/web/packages/Hotelling/index.html)
    - The Hotelling package was released under the General Public License (GPL), version 3 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-3
- [imp4p](https://cran.r-project.org/web/packages/imp4p/index.html)
    - The imp4p package was released under the General Public License (GPL), version 3 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-3
- [impute](http://www.bioconductor.org/packages/release/bioc/html/impute.html)
    - The impute consists of the following General Public License (GPL), version 2 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-2
- [iq](https://cran.r-project.org/web/packages/iq/index.html)
    - The iq package was released under the BSD/3clause license. Licence terms are available here: https://opensource.org/licenses/BSD-3-Clause and here: https://cran.r-project.org/web/packages/iq/LICENSE
- [lawstat](https://cran.r-project.org/web/packages/lawstat/index.html)
    - The lawstat package was released under the General Public License (GPL), version 3 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-3
- [limma](https://bioconductor.org/packages/release/bioc/html/limma.html)
    - The limma package was released under the General Public License (GPL), version 2 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-2
- [limpa](https://www.bioconductor.org/packages/release/bioc/html/limpa.html)
    - The limpa package was released under the General Public License (GPL), version 2 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-2
- [Peptides](https://cran.r-project.org/web/packages/Peptides/index.html)
    - The Peptides package consists of the General Public License (GPL), version 2 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-2
- [pcaMethods](https://www.bioconductor.org/packages/release/bioc/html/pcaMethods.html)
    - The pcaMethods package was released under the General Public License (GPL), version 3 (or higher) license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-3
- [plotly](https://cran.r-project.org/web/packages/plotly/index.html)
    - The plotly package was released under the MIT license and License file. Licence terms are available here: https://cran.r-project.org/web/licenses/MIT and https://cran.r-project.org/web/packages/plotly/LICENSE
- [preprocessCore](https://www.bioconductor.org/packages/release/bioc/html/preprocessCore.html)
    - The preprocessCore package was released under the the GNU Library General Public (LGPL) License, version 2 (or higher) license. Licence terms are available here: https://www.r-project.org/Licenses/LGPL-2
- [proDA](https://const-ae.github.io/proDA/)
    - The proDA package was released under the GPL-3 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-3
- [pvca](https://bioconductor.org/packages/release/bioc/html/pvca.html)
    - The pvca package was released under the LGPL license. Licence terms are available here: https://www.gnu.org/licenses/lgpl-3.0.html#license-text
- [robCompositions](https://cran.r-project.org/web/packages/robCompositions/index.html)
    - The robCompositions package was released under the General Public License (GPL), version 3 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-3
- [rrcovNA](https://cran.r-project.org/web/packages/rrcovNA/index.html)
    - The rrcovNA package was released under the General Public License (GPL), version 3 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-3
- [Rserve](https://cran.r-project.org/web/packages/Rserve/index.html)
    - The Rserve package was released under the General Public License (GPL), version 2 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-2
- [shiny](https://cran.r-project.org/web/packages/shiny/index.html)
    - The shiny package was released under the MIT license and License file. Licence terms are available here: https://cran.r-project.org/web/licenses/MIT and https://cran.r-project.org/web/packages/shiny/LICENSE 
- [sROC](https://cran.r-project.org/web/packages/sROC/index.html)
    - Using archived version. The sva package was released under the General Public License (GPL), version 3 license. Licence terms are available here: https://www.r-project.org/Licenses/GPL-3
- [sva](https://bioconductor.org/packages/release/bioc/html/sva.html)
    - The sva package was released under the Artistic-2.0 license. Licence terms are available here: https://opensource.org/licenses/Artistic-2.0
- [tidyverse](https://cran.r-project.org/web/packages/tidyverse/index.html)
    - The tidyverse package was released under the MIT license and License file. Licence terms are available here: https://cran.r-project.org/web/licenses/MIT and https://cran.r-project.org/web/packages/tidyverse/LICENSE
- [umap](https://cran.r-project.org/web/packages/umap/index.html)
    - The tidyverse package was released under the MIT license and License file. Licence terms are available here: https://cran.r-project.org/web/licenses/MIT and https://cran.r-project.org/web/packages/umap/LICENSE
- [UpSetR](https://cran.r-project.org/web/packages/UpSetR/index.html)
    - UpSet application (https://caleydo.org/tools/upset/) (The UpSet application was released under the MIT license. Licence terms are available here: https://github.com/VCG/upset/blob/master/LICENSE)
- [vsn](https://bioconductor.org/packages/release/bioc/html/vsn.html)
    - The vsn package was released under the Artistic-2.0 license. Licence terms are available here: https://opensource.org/licenses/Artistic-2.0

#### Other applications

- [Reactome API](https://reactome.org/ContentService/)
  - Selected API of the Reactome pathway database, for more details see documentation of individual metanodes
  - The Reactome API consists of the two Creative Commons licenses: Creative Commons Public Domain (CC0) License and Creative Commons Attribution 4.0 International (CC BY 4.0) License. Licence terms are available here: https://reactome.org/license

- [STRING API](https://string-db.org/help/api/)
    - Selected API of the STRING database are utilized
    - All data and download files in STRING are freely available under the Creative Commons Attribution 4.0 (CC BY 4.0) license. License terms are available here: http://creativecommons.org/licenses/by/4.0/

- [UpSet](http://vcg.github.io/upset/about/)
  - Local copy of the project is under the Applications subfolder.
  - The UpSet application consists of the following MIT license. Licence terms are available here: https://github.com/VCG/upset/blob/master/LICENSE

- [UniProt API](https://www.uniprot.org/help/api)
  - Selected API of the UniProt knowledge database are utilized
  - The UniProt API consists of the following Creative Commons Attribution (CC BY 4.0) License. Licence terms are available here: http://creativecommons.org/licenses/by/4.0/


## Do you have a question or wants to get involved?
The project is maintained by people from several laboratories (see below), but each metanode has 'contact person' who should be contacted first in case of any question. You can also [create an issue here](https://github.com/OmicsWorkflows/KNIME_metanodes/issues/new).

If you want to contribute to the project, contact us at david.potesil@ceitec.muni.cz.

### Code of Conduct
This project and everyone participating in it is governed by the [Code of Conduct](../master/code-of-conduct.md). By participating, you are expected to uphold this code. Please report any unacceptable behavior.

# Contributors

The project is maintained by people from several laboratories (in alphabetical order):
- [Laboratory of cellular communication](http://www.sci.muni.cz/bryjalab/), Department of Experimental Biology, Faculty of Science, Masaryk University, Brno, Czech Republic 
  - Kristína Gömöryová
- [Proteomics Research group](https://www.ceitec.eu/proteomics-zbynek-zdrahal/rg49), Central European Institute of Technology, Masaryk University, Brno, Czech Republic
  - Michal Cupák
  - Karolina Kryštofová
  - David Potěšil
- former collaborators
  - Anna Schneiderová

# Licence
This version of metanodes is available under the GNU GPL 3.0 License (see the [LICENSE](../master/LICENSE) file for details), unless stated otherwise.