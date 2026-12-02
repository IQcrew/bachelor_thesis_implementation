//@[ hal_reg
#ifndef RTD_PERIPH_H
#define RTD_PERIPH_H

/* Register layouts. On the host the instances live in mock/mock_hw.c. */
#include "rtd/reg.h"
//@[ gpio_dir

typedef struct {
    reg32_t PDOR;   /* data output */
    reg32_t PDIR;   /* data input */
    reg32_t PDDR;   /* direction, 1 = output */
//@[ gpio_irq
    reg32_t ISFR;   /* interrupt flags, w1c */
    reg32_t IER;    /* rising edge interrupt enable */
//@]
} GPIO_Type;

extern GPIO_Type rtd_gpio0;
#define GPIO0 (&rtd_gpio0)
//@]
//@[ pit_basic

#define PIT_CHANNELS 2u

typedef struct {
    reg32_t LDVAL;
    reg32_t CVAL;
    reg32_t TCTRL;
    reg32_t TFLG;
} PIT_Channel_Type;

typedef struct {
    PIT_Channel_Type CH[PIT_CHANNELS];
} PIT_Type;

#define PIT_TCTRL_TEN BIT(0)
#define PIT_TCTRL_TIE BIT(1)
#define PIT_TFLG_TIF  BIT(0)

extern PIT_Type rtd_pit0;
#define PIT0 (&rtd_pit0)
//@]
//@[ pwm_init

typedef struct {
    reg32_t CTRL;
    reg32_t MCTRL;
    reg32_t MOD;       /* period in clock ticks */
    reg32_t VAL[3];    /* buffered compare values */
    reg32_t VALA[3];   /* compare values the outputs use */
    reg32_t OUTEN;
//@[ pwm_deadtime
    reg32_t DTCNT;
//@]
//@[ pwm_fault
    reg32_t FSTS;      /* w1c */
    reg32_t FCTRL;
//@]
//@[ pwm_reload
    reg32_t STS;       /* w1c */
    reg32_t INTEN;
//@]
} PWM_Type;

#define PWM_CTRL_RUN   BIT(0)
//@[ pwm_center
#define PWM_CTRL_CENTER BIT(1)
//@]
#define PWM_MCTRL_LDOK BIT(0)
#define PWM_OUTEN_ALL  0x3Fu
//@[ pwm_fault
#define PWM_FSTS_FAULT BIT(0)
#define PWM_FCTRL_IE   BIT(0)
//@]
//@[ pwm_reload
#define PWM_STS_RF     BIT(0)
#define PWM_INTEN_RIE  BIT(0)
//@]

extern PWM_Type rtd_pwm0;
#define PWM0 (&rtd_pwm0)
//@]
//@[ adc_single

#define ADC_CHANNELS 4u

typedef struct {
    reg32_t SC;                 /* start and mode bits */
    reg32_t CHSEL;              /* bit mask of channels to convert */
    reg32_t R[ADC_CHANNELS];    /* results */
    reg32_t STAT;               /* flags, w1c */
//@[ adc_irq
    reg32_t IE;
//@]
//@[ adc_avg
    reg32_t CFG;                /* log2 of the number of averaged samples */
//@]
//@[ adc_cal
    reg32_t OFS[ADC_CHANNELS];  /* offset subtracted by hardware */
//@]
} ADC_Type;

#define ADC_SC_START   BIT(0)
//@[ adc_irq
#define ADC_SC_HWTRIG  BIT(1)
//@]
#define ADC_STAT_COCO(ch) BIT(ch)
#define ADC_STAT_COCO_MASK 0x0Fu
//@[ adc_ovr
#define ADC_STAT_OVR   BIT(8)
//@]

extern ADC_Type rtd_adc0;
#define ADC0 (&rtd_adc0)
//@]
//@[ dma_xfer

#define DMA_CHANNELS 2u

typedef struct {
    volatile uintptr_t SADDR;
    volatile uintptr_t DADDR;
    reg32_t SOFF;
    reg32_t DOFF;
    reg32_t NBYTES;     /* bytes per request */
    reg32_t CITER;      /* requests left */
    reg32_t BITER;      /* requests per major loop */
    reg32_t CSR;
    reg32_t SLAST;      /* added to SADDR after the major loop, signed */
    reg32_t DLAST;
} DMA_TCD_Type;

typedef struct {
    DMA_TCD_Type TCD[DMA_CHANNELS];
    reg32_t ERQ;        /* request enable */
    reg32_t INT;        /* interrupt flags, w1c */
//@[ dma_error
    reg32_t ERR;        /* error flags, w1c */
//@]
} DMA_Type;

#define DMA_CSR_INTMAJOR BIT(0)
#define DMA_CSR_DONE     BIT(1)
//@[ dma_half
#define DMA_CSR_INTHALF  BIT(2)
#define DMA_CSR_HALF     BIT(3)
//@]
//@[ dma_circ
#define DMA_CSR_DREQ     BIT(4)   /* stop after one major loop */
//@]

extern DMA_Type rtd_dma0;
#define DMA0 (&rtd_dma0)
//@]
//@[ sai_clock

typedef struct {
    reg32_t TCSR;
    reg32_t TCR_DIV;
    reg32_t TDR;
} SAI_Type;

#define SAI_TCSR_TE   BIT(0)
//@[ sai_tx
#define SAI_TCSR_FRDE BIT(1)   /* FIFO request raises a DMA request */
//@]

extern SAI_Type rtd_sai0;
#define SAI0 (&rtd_sai0)
//@]
//@[ motor_state

/* Rotor position sensor, 65536 counts per electrical revolution. */
typedef struct {
    reg32_t POS;
} ENC_Type;

extern ENC_Type rtd_enc0;
#define ENC0 (&rtd_enc0)
//@]

#endif
//@]
