/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file           : main.c
  * @brief          : Main program body
  ******************************************************************************
  * @attention
  *
  * Copyright (c) 2026 STMicroelectronics.
  * All rights reserved.
  *
  * This software is licensed under terms that can be found in the LICENSE file
  * in the root directory of this software component.
  * If no LICENSE file comes with this software, it is provided AS-IS.
  *
  ******************************************************************************
  */
/* USER CODE END Header */
/* Includes ------------------------------------------------------------------*/
#include "main.h"

/* Private includes ----------------------------------------------------------*/
/* USER CODE BEGIN Includes */
#include <math.h>
#include <stdio.h>
/* USER CODE END Includes */

/* Private typedef -----------------------------------------------------------*/
/* USER CODE BEGIN PTD */

/* USER CODE END PTD */

/* Private define ------------------------------------------------------------*/
/* USER CODE BEGIN PD */
#define INA226_ADDR (0x40 << 1)
/* USER CODE END PD */

/* Private macro -------------------------------------------------------------*/
/* USER CODE BEGIN PM */

/* USER CODE END PM */

/* Private variables ---------------------------------------------------------*/
I2C_HandleTypeDef hi2c2;
DMA_HandleTypeDef hdma_i2c2_rx;

UART_HandleTypeDef hlpuart1;

TIM_HandleTypeDef htim2;
TIM_HandleTypeDef htim3;

/* USER CODE BEGIN PV */
volatile uint16_t phase = 0;
uint8_t duty_percent = 5;
uint16_t measurement_count = 0;

uint8_t ina_rx[3];

volatile int32_t latest_shunt = 0;
volatile uint8_t sample_ready = 0;
volatile uint8_t i2c_dma_error = 0;
/* USER CODE END PV */

/* Private function prototypes -----------------------------------------------*/
void SystemClock_Config(void);
static void MX_GPIO_Init(void);
static void MX_DMA_Init(void);
static void MX_TIM3_Init(void);
static void MX_LPUART1_UART_Init(void);
static void MX_TIM2_Init(void);
static void MX_I2C2_Init(void);
/* USER CODE BEGIN PFP */
uint16_t INA226_Read(uint8_t reg);
void INA226_Write(uint8_t reg, uint16_t value);
int32_t INA228_Read24(uint8_t reg);
void INA228_StartReadDMA(void);
/* USER CODE END PFP */

/* Private user code ---------------------------------------------------------*/
/* USER CODE BEGIN 0 */
void INA228_StartReadDMA(void)
{
    HAL_StatusTypeDef status;

    status = HAL_I2C_Master_Receive_DMA(
        &hi2c2,
        INA226_ADDR,
        ina_rx,
        3
    );

    if (status != HAL_OK)
    {
        i2c_dma_error = 1;
    }
}

void HAL_I2C_MasterRxCpltCallback(I2C_HandleTypeDef *hi2c)
{
    if (hi2c->Instance == I2C2)
    {
        int32_t value;

        value = ((uint32_t)ina_rx[0] << 16) |
                ((uint32_t)ina_rx[1] << 8) |
                ina_rx[2];

        // Знаковое расширение 24-битного значения
        if (value & 0x800000)
            value |= 0xFF000000;

        latest_shunt = (int32_t)value;
        sample_ready = 1;

        INA228_StartReadDMA();
    }
}

void HAL_I2C_ErrorCallback(I2C_HandleTypeDef *hi2c)
{
    if (hi2c->Instance == I2C2)
    {
        i2c_dma_error = 1;
    }
}
/* USER CODE END 0 */

/**
  * @brief  The application entry point.
  * @retval int
  */
int main(void)
{

  /* USER CODE BEGIN 1 */

  /* USER CODE END 1 */

  /* MCU Configuration--------------------------------------------------------*/

  /* Reset of all peripherals, Initializes the Flash interface and the Systick. */
  HAL_Init();

  /* USER CODE BEGIN Init */

  /* USER CODE END Init */

  /* Configure the system clock */
  SystemClock_Config();

  /* USER CODE BEGIN SysInit */

  /* USER CODE END SysInit */

  /* Initialize all configured peripherals */
  MX_GPIO_Init();
  MX_DMA_Init();
  MX_TIM3_Init();
  MX_LPUART1_UART_Init();
  MX_TIM2_Init();
  MX_I2C2_Init();
  /* USER CODE BEGIN 2 */
  TIM_MasterConfigTypeDef master = {0};
  master.MasterOutputTrigger = TIM_TRGO_UPDATE;
  master.MasterSlaveMode = TIM_MASTERSLAVEMODE_ENABLE;

  HAL_TIMEx_MasterConfigSynchronization(&htim3, &master);
  __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, 50);
  __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_2, 950);


  uint8_t previous_mode = 0;
  uint8_t current_mode = 1;
  uint32_t mode_start = HAL_GetTick();

  #define DUTY_PERCENT 70

  uint32_t period = __HAL_TIM_GET_AUTORELOAD(&htim3) + 1;
  uint32_t ccr = period * DUTY_PERCENT / 100;
  uint32_t ccr_2 = period * (DUTY_PERCENT+100)/2/100;
  char msg[64];


  INA226_Write(0x01, 0xA000);
  uint16_t config_set = INA226_Read(0x01);


  uint8_t reg = 0x04;

  HAL_I2C_Master_Transmit(
      &hi2c2,
      INA226_ADDR,
      &reg,
      1,
      100
  );

  INA228_StartReadDMA();



  /* USER CODE END 2 */

  /* Infinite loop */
  /* USER CODE BEGIN WHILE */
  while (1)
  {
	  if (HAL_GetTick() - mode_start >= 1000)
	      {
	          current_mode++;
	          if (current_mode > 3)
	              current_mode = 1;

	          mode_start = HAL_GetTick();
	      }
	  if (current_mode != previous_mode)
		  {

			  switch (current_mode)
			  {
				  // MODE 1 — симметричный
				  case 1:
				  {
					  HAL_TIM_PWM_Stop(&htim2, TIM_CHANNEL_1);
					  HAL_TIM_PWM_Stop(&htim3, TIM_CHANNEL_1);

					  __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, ccr_2);
					  __HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_1, ccr_2);
					  TIM_SlaveConfigTypeDef slave = {0};

					  slave.SlaveMode = TIM_SLAVEMODE_TRIGGER;
					  slave.InputTrigger = TIM_TS_ITR2;

					  HAL_TIM_SlaveConfigSynchro(&htim2, &slave);

					  __HAL_TIM_SET_COUNTER(&htim2, 0);
					  __HAL_TIM_SET_COUNTER(&htim3, 0);

					  // Сначала запускаем Slave — он будет ждать триггер
					  HAL_TIM_PWM_Start(&htim2, TIM_CHANNEL_1);

					  // Затем запускаем Master
					  HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);

					  break;
				  }

				  // MODE 2 — работает только CH1
				  case 2:
				  {
					  TIM_SlaveConfigTypeDef slave = {0};
					  slave.SlaveMode = TIM_SLAVEMODE_DISABLE;
					  HAL_TIM_SlaveConfigSynchro(&htim2, &slave);

					  HAL_TIM_PWM_Stop(&htim2, TIM_CHANNEL_1);
					  HAL_TIM_PWM_Stop(&htim3, TIM_CHANNEL_1);

					  __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, ccr);

					  HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);

					  break;
				  }

				  // MODE 3 — симметричный со сдвигом фазы
				  case 3:
				  {
					  HAL_TIM_PWM_Stop(&htim2, TIM_CHANNEL_1);
					  HAL_TIM_PWM_Stop(&htim3, TIM_CHANNEL_1);

					  TIM_SlaveConfigTypeDef slave = {0};

					  slave.SlaveMode = TIM_SLAVEMODE_TRIGGER;
					  slave.InputTrigger = TIM_TS_ITR2;

					  HAL_TIM_SlaveConfigSynchro(&htim2, &slave);



					  __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, ccr_2);
					  __HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_1, ccr_2);

					  uint32_t phase = period / 2;

					  __HAL_TIM_SET_COUNTER(&htim2, phase);

					  HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);
					  HAL_TIM_PWM_Start(&htim2, TIM_CHANNEL_1);

					  break;
				  }
			  }

			  uint8_t packet[4] = {0x02, current_mode, 0, 0};
			  HAL_UART_Transmit(&hlpuart1, packet, 4, 100);
	          previous_mode = current_mode;
	      }


//	  	  int16_t shunt = (int16_t)INA228_Read24(0x04);


//	      float current = shunt * 2.5e-6f / 0.1f;
//	      int len = snprintf(msg, sizeof(msg), "%.6f\r\n", current);

//	      int16_t current_uA = (int16_t)shunt;
//	      int len = snprintf(msg, sizeof(msg), "%ld\r\n", (int16_t)current_uA);
//	      HAL_UART_Transmit(&hlpuart1, (uint8_t*)msg, len, 100);
//


//		  uint16_t raw = (uint16_t)shunt;
//
//		  uint8_t packet[3];
//		  packet[0] = 0x01;
//		  packet[1] = raw & 0xFF;
//		  packet[2] = raw >> 8;
//
//		  HAL_UART_Transmit(&hlpuart1, packet, 3, 100);

	  	if (sample_ready)
	  	{
	  	    sample_ready = 0;

	  	    uint32_t raw = (uint32_t)latest_shunt;

	  	    uint8_t packet[4];

	  	    packet[0] = 0x01;
	  	    packet[1] = latest_shunt & 0xFF;
	  	    packet[2] = (latest_shunt >> 8) & 0xFF;
	  	    packet[3] = (latest_shunt >> 16) & 0xFF;

	  	    HAL_UART_Transmit(&hlpuart1, packet, 4, HAL_MAX_DELAY);
	  	}


	  	if (i2c_dma_error)
	  	{
	  	    i2c_dma_error = 0;

	  	    if (HAL_I2C_GetState(&hi2c2) == HAL_I2C_STATE_READY)
	  	    {
	  	        INA228_StartReadDMA();
	  	    }
	  	}

    /* USER CODE END WHILE */

    /* USER CODE BEGIN 3 */
  }
  /* USER CODE END 3 */
}

/**
  * @brief System Clock Configuration
  * @retval None
  */
void SystemClock_Config(void)
{
  RCC_OscInitTypeDef RCC_OscInitStruct = {0};
  RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};

  /** Configure the main internal regulator output voltage
  */
  HAL_PWREx_ControlVoltageScaling(PWR_REGULATOR_VOLTAGE_SCALE1_BOOST);

  /** Initializes the RCC Oscillators according to the specified parameters
  * in the RCC_OscInitTypeDef structure.
  */
  RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSI;
  RCC_OscInitStruct.HSIState = RCC_HSI_ON;
  RCC_OscInitStruct.HSICalibrationValue = RCC_HSICALIBRATION_DEFAULT;
  RCC_OscInitStruct.PLL.PLLState = RCC_PLL_ON;
  RCC_OscInitStruct.PLL.PLLSource = RCC_PLLSOURCE_HSI;
  RCC_OscInitStruct.PLL.PLLM = RCC_PLLM_DIV4;
  RCC_OscInitStruct.PLL.PLLN = 85;
  RCC_OscInitStruct.PLL.PLLP = RCC_PLLP_DIV2;
  RCC_OscInitStruct.PLL.PLLQ = RCC_PLLQ_DIV2;
  RCC_OscInitStruct.PLL.PLLR = RCC_PLLR_DIV2;
  if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK)
  {
    Error_Handler();
  }

  /** Initializes the CPU, AHB and APB buses clocks
  */
  RCC_ClkInitStruct.ClockType = RCC_CLOCKTYPE_HCLK|RCC_CLOCKTYPE_SYSCLK
                              |RCC_CLOCKTYPE_PCLK1|RCC_CLOCKTYPE_PCLK2;
  RCC_ClkInitStruct.SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK;
  RCC_ClkInitStruct.AHBCLKDivider = RCC_SYSCLK_DIV1;
  RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV1;
  RCC_ClkInitStruct.APB2CLKDivider = RCC_HCLK_DIV1;

  if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_4) != HAL_OK)
  {
    Error_Handler();
  }
}

/**
  * @brief I2C2 Initialization Function
  * @param None
  * @retval None
  */
static void MX_I2C2_Init(void)
{

  /* USER CODE BEGIN I2C2_Init 0 */

  /* USER CODE END I2C2_Init 0 */

  /* USER CODE BEGIN I2C2_Init 1 */

  /* USER CODE END I2C2_Init 1 */
  hi2c2.Instance = I2C2;
  hi2c2.Init.Timing = 0x4052060F;
  hi2c2.Init.OwnAddress1 = 0;
  hi2c2.Init.AddressingMode = I2C_ADDRESSINGMODE_7BIT;
  hi2c2.Init.DualAddressMode = I2C_DUALADDRESS_DISABLE;
  hi2c2.Init.OwnAddress2 = 0;
  hi2c2.Init.OwnAddress2Masks = I2C_OA2_NOMASK;
  hi2c2.Init.GeneralCallMode = I2C_GENERALCALL_DISABLE;
  hi2c2.Init.NoStretchMode = I2C_NOSTRETCH_DISABLE;
  if (HAL_I2C_Init(&hi2c2) != HAL_OK)
  {
    Error_Handler();
  }

  /** Configure Analogue filter
  */
  if (HAL_I2CEx_ConfigAnalogFilter(&hi2c2, I2C_ANALOGFILTER_ENABLE) != HAL_OK)
  {
    Error_Handler();
  }

  /** Configure Digital filter
  */
  if (HAL_I2CEx_ConfigDigitalFilter(&hi2c2, 0) != HAL_OK)
  {
    Error_Handler();
  }

  /** I2C Fast mode Plus enable
  */
  HAL_I2CEx_EnableFastModePlus(I2C_FASTMODEPLUS_I2C2);
  /* USER CODE BEGIN I2C2_Init 2 */

  /* USER CODE END I2C2_Init 2 */

}

/**
  * @brief LPUART1 Initialization Function
  * @param None
  * @retval None
  */
static void MX_LPUART1_UART_Init(void)
{

  /* USER CODE BEGIN LPUART1_Init 0 */

  /* USER CODE END LPUART1_Init 0 */

  /* USER CODE BEGIN LPUART1_Init 1 */

  /* USER CODE END LPUART1_Init 1 */
  hlpuart1.Instance = LPUART1;
  hlpuart1.Init.BaudRate = 921600;
  hlpuart1.Init.WordLength = UART_WORDLENGTH_8B;
  hlpuart1.Init.StopBits = UART_STOPBITS_1;
  hlpuart1.Init.Parity = UART_PARITY_NONE;
  hlpuart1.Init.Mode = UART_MODE_TX_RX;
  hlpuart1.Init.HwFlowCtl = UART_HWCONTROL_NONE;
  hlpuart1.Init.OneBitSampling = UART_ONE_BIT_SAMPLE_DISABLE;
  hlpuart1.Init.ClockPrescaler = UART_PRESCALER_DIV1;
  hlpuart1.AdvancedInit.AdvFeatureInit = UART_ADVFEATURE_NO_INIT;
  if (HAL_UART_Init(&hlpuart1) != HAL_OK)
  {
    Error_Handler();
  }
  if (HAL_UARTEx_SetTxFifoThreshold(&hlpuart1, UART_TXFIFO_THRESHOLD_1_8) != HAL_OK)
  {
    Error_Handler();
  }
  if (HAL_UARTEx_SetRxFifoThreshold(&hlpuart1, UART_RXFIFO_THRESHOLD_1_8) != HAL_OK)
  {
    Error_Handler();
  }
  if (HAL_UARTEx_DisableFifoMode(&hlpuart1) != HAL_OK)
  {
    Error_Handler();
  }
  /* USER CODE BEGIN LPUART1_Init 2 */

  /* USER CODE END LPUART1_Init 2 */

}

/**
  * @brief TIM2 Initialization Function
  * @param None
  * @retval None
  */
static void MX_TIM2_Init(void)
{

  /* USER CODE BEGIN TIM2_Init 0 */

  /* USER CODE END TIM2_Init 0 */

  TIM_MasterConfigTypeDef sMasterConfig = {0};
  TIM_OC_InitTypeDef sConfigOC = {0};

  /* USER CODE BEGIN TIM2_Init 1 */

  /* USER CODE END TIM2_Init 1 */
  htim2.Instance = TIM2;
  htim2.Init.Prescaler = 16;
  htim2.Init.CounterMode = TIM_COUNTERMODE_UP;
  htim2.Init.Period = 31999;
  htim2.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
  htim2.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
  if (HAL_TIM_PWM_Init(&htim2) != HAL_OK)
  {
    Error_Handler();
  }
  sMasterConfig.MasterOutputTrigger = TIM_TRGO_RESET;
  sMasterConfig.MasterSlaveMode = TIM_MASTERSLAVEMODE_DISABLE;
  if (HAL_TIMEx_MasterConfigSynchronization(&htim2, &sMasterConfig) != HAL_OK)
  {
    Error_Handler();
  }
  sConfigOC.OCMode = TIM_OCMODE_PWM2;
  sConfigOC.Pulse = 0;
  sConfigOC.OCPolarity = TIM_OCPOLARITY_HIGH;
  sConfigOC.OCFastMode = TIM_OCFAST_DISABLE;
  if (HAL_TIM_PWM_ConfigChannel(&htim2, &sConfigOC, TIM_CHANNEL_1) != HAL_OK)
  {
    Error_Handler();
  }
  /* USER CODE BEGIN TIM2_Init 2 */

  /* USER CODE END TIM2_Init 2 */
  HAL_TIM_MspPostInit(&htim2);

}

/**
  * @brief TIM3 Initialization Function
  * @param None
  * @retval None
  */
static void MX_TIM3_Init(void)
{

  /* USER CODE BEGIN TIM3_Init 0 */

  /* USER CODE END TIM3_Init 0 */

  TIM_ClockConfigTypeDef sClockSourceConfig = {0};
  TIM_MasterConfigTypeDef sMasterConfig = {0};
  TIM_OC_InitTypeDef sConfigOC = {0};

  /* USER CODE BEGIN TIM3_Init 1 */

  /* USER CODE END TIM3_Init 1 */
  htim3.Instance = TIM3;
  htim3.Init.Prescaler = 16;
  htim3.Init.CounterMode = TIM_COUNTERMODE_UP;
  htim3.Init.Period = 31999;
  htim3.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
  htim3.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
  if (HAL_TIM_Base_Init(&htim3) != HAL_OK)
  {
    Error_Handler();
  }
  sClockSourceConfig.ClockSource = TIM_CLOCKSOURCE_INTERNAL;
  if (HAL_TIM_ConfigClockSource(&htim3, &sClockSourceConfig) != HAL_OK)
  {
    Error_Handler();
  }
  if (HAL_TIM_PWM_Init(&htim3) != HAL_OK)
  {
    Error_Handler();
  }
  sMasterConfig.MasterOutputTrigger = TIM_TRGO_RESET;
  sMasterConfig.MasterSlaveMode = TIM_MASTERSLAVEMODE_DISABLE;
  if (HAL_TIMEx_MasterConfigSynchronization(&htim3, &sMasterConfig) != HAL_OK)
  {
    Error_Handler();
  }
  sConfigOC.OCMode = TIM_OCMODE_PWM1;
  sConfigOC.Pulse = 0;
  sConfigOC.OCPolarity = TIM_OCPOLARITY_HIGH;
  sConfigOC.OCFastMode = TIM_OCFAST_DISABLE;
  if (HAL_TIM_PWM_ConfigChannel(&htim3, &sConfigOC, TIM_CHANNEL_1) != HAL_OK)
  {
    Error_Handler();
  }
  sConfigOC.OCMode = TIM_OCMODE_PWM2;
  if (HAL_TIM_PWM_ConfigChannel(&htim3, &sConfigOC, TIM_CHANNEL_2) != HAL_OK)
  {
    Error_Handler();
  }
  /* USER CODE BEGIN TIM3_Init 2 */

  /* USER CODE END TIM3_Init 2 */
  HAL_TIM_MspPostInit(&htim3);

}

/**
  * Enable DMA controller clock
  */
static void MX_DMA_Init(void)
{

  /* DMA controller clock enable */
  __HAL_RCC_DMAMUX1_CLK_ENABLE();
  __HAL_RCC_DMA1_CLK_ENABLE();

  /* DMA interrupt init */
  /* DMA1_Channel1_IRQn interrupt configuration */
  HAL_NVIC_SetPriority(DMA1_Channel1_IRQn, 0, 0);
  HAL_NVIC_EnableIRQ(DMA1_Channel1_IRQn);

}

/**
  * @brief GPIO Initialization Function
  * @param None
  * @retval None
  */
static void MX_GPIO_Init(void)
{
  /* USER CODE BEGIN MX_GPIO_Init_1 */

  /* USER CODE END MX_GPIO_Init_1 */

  /* GPIO Ports Clock Enable */
  __HAL_RCC_GPIOC_CLK_ENABLE();
  __HAL_RCC_GPIOF_CLK_ENABLE();
  __HAL_RCC_GPIOA_CLK_ENABLE();
  __HAL_RCC_GPIOB_CLK_ENABLE();

  /* USER CODE BEGIN MX_GPIO_Init_2 */

  /* USER CODE END MX_GPIO_Init_2 */
}

/* USER CODE BEGIN 4 */

void INA226_Write(uint8_t reg, uint16_t value)
{
    uint8_t data[2] = {
        (uint8_t)(value >> 8),
        (uint8_t)value
    };

    HAL_I2C_Mem_Write(
        &hi2c2,
        INA226_ADDR,
        reg,
        I2C_MEMADD_SIZE_8BIT,
        data,
        2,
        100
    );
}

volatile HAL_StatusTypeDef ina_status;
volatile uint32_t ina_error;

uint16_t INA226_Read(uint8_t reg)
{
    uint8_t data[2] = {0};

    ina_status = HAL_I2C_Mem_Read(
        &hi2c2, INA226_ADDR, reg,
        I2C_MEMADD_SIZE_8BIT, data, 2, 100
    );

	  ina_error = hi2c2.ErrorCode;

    if (ina_status != HAL_OK)
        return 0xFFFF;

    return ((uint16_t)data[0] << 8) | data[1];
}

int32_t INA228_Read24(uint8_t reg)
{
    uint8_t data[3] = {0};

    ina_status = HAL_I2C_Mem_Read(
        &hi2c2, INA226_ADDR, reg,
        I2C_MEMADD_SIZE_8BIT, data, 3, 100
    );

    ina_error = hi2c2.ErrorCode;

    if (ina_status != HAL_OK)
        return -1;

    uint32_t value = ((uint32_t)data[0] << 16) |
                     ((uint32_t)data[1] << 8) |
                     data[2];

    // Преобразование 24-битного числа со знаком
    if (value & 0x800000)
        value |= 0xFF000000;

    return (int32_t)value;
}
/* USER CODE END 4 */

/**
  * @brief  This function is executed in case of error occurrence.
  * @retval None
  */
void Error_Handler(void)
{
  /* USER CODE BEGIN Error_Handler_Debug */
  /* User can add his own implementation to report the HAL error return state */
  __disable_irq();
  while (1)
  {
  }
  /* USER CODE END Error_Handler_Debug */
}
#ifdef USE_FULL_ASSERT
/**
  * @brief  Reports the name of the source file and the source line number
  *         where the assert_param error has occurred.
  * @param  file: pointer to the source file name
  * @param  line: assert_param error line source number
  * @retval None
  */
void assert_failed(uint8_t *file, uint32_t line)
{
  /* USER CODE BEGIN 6 */
  /* User can add his own implementation to report the file name and line number,
     ex: printf("Wrong parameters value: file %s on line %d\r\n", file, line) */
  /* USER CODE END 6 */
}
#endif /* USE_FULL_ASSERT */
