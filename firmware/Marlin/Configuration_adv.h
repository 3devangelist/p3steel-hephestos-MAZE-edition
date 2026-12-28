/**
 * A configuração está na pasta /config, na raiz do repositório.
 * A impressora escolhe-se em /config/impressora.h. Não edites este ficheiro.
 */
#include "../../config/impressora.h"
#ifdef P3STEEL_SKR
  #include "../../config/skr/Configuration_adv.h"
#else
  #include "../../config/ramps/Configuration_adv.h"
#endif
