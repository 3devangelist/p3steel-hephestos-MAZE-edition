/**
 * Escolhe aqui a impressora para a qual vais compilar.
 * Deixa ativa só UMA das duas linhas.
 *
 * RAMPS: ambiente mega2560 no PlatformIO.
 * SKR:   ambiente STM32F103RC_btt no PlatformIO.
 */
#pragma once

#define P3STEEL_RAMPS
//#define P3STEEL_SKR

#if defined(P3STEEL_RAMPS) == defined(P3STEEL_SKR)
  #error "Escolhe uma impressora em config/impressora.h: P3STEEL_RAMPS ou P3STEEL_SKR."
#endif
