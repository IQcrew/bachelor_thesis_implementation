#@[ init
# rtdrive

Small real-time driver and control library in C: fixed-point math, peripheral
drivers with interrupt handlers, and application loops. It builds and runs on a
PC against a register-level hardware mock.

This is simulated example code. It is not NXP code and does not target a real chip.

    make test
#@]
#@[ docs_layout

## Layout

| Folder | Content |
|---|---|
| `include/rtd` | public headers |
| `src/math` | fixed-point math, transforms, controllers, filters |
| `src/hal` | register access and interrupt controller |
| `src/drivers` | peripheral drivers and their interrupt handlers |
| `mock` | simulated registers and peripherals |
| `test` | unit, driver (mock hardware), integration and system tests |
#@]
#@[ docs_irq

## Interrupts

A lower priority number is served first. The mock never runs a handler by
itself: tests call `irq_dispatch()` after they advanced a peripheral.
#@]
#@[ docs_motor

## Motor control

The current loop runs from the ADC interrupt, the speed loop from the timer
interrupt. Angles are 16 bit, 65536 per electrical revolution.
#@]
#@[ docs_audio

## Audio

The serial audio interface is fed by a circular DMA transfer. Each half is
refilled while the other one is being sent.
#@]
