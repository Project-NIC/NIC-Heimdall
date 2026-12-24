# The protocol core on a PC. The firmware compiles the same nic_proto.c for its MCU.
CC     ?= cc
CFLAGS ?= -std=c99 -O2 -Wall -Wextra -Wpedantic -Werror

test/test_proto: nic_proto.c nic_proto.h test/test_proto.c
	$(CC) $(CFLAGS) -o $@ nic_proto.c test/test_proto.c

test/test_load: nic_proto.c nic_load.c nic_proto.h nic_load.h test/test_load.c
	$(CC) $(CFLAGS) -o $@ nic_proto.c nic_load.c test/test_load.c

test/test_card: nic_proto.c nic_card.c nic_proto.h nic_card.h test/test_card.c
	$(CC) $(CFLAGS) -o $@ nic_proto.c nic_card.c test/test_card.c

ARCH = ../archive/ref/c
NIC_SDK ?= ../../../NIC-SDK
CORE = $(NIC_SDK)/nrc/nrc.c $(NIC_SDK)/mlf/mlf.c

test/test_sweep: nic_proto.c nic_sweep.c nic_sweep.h test/test_sweep.c
	$(CC) $(CFLAGS) -o $@ nic_proto.c nic_sweep.c test/test_sweep.c

test/test_cells: nic_proto.c nic_load.c nic_cells.c nic_cells.h test/test_cells.c
	$(CC) $(CFLAGS) -o $@ nic_proto.c nic_load.c nic_cells.c test/test_cells.c

test/test_ingest: nic_proto.c nic_ingest.c nic_ingest.h test/test_ingest.c $(ARCH)/hnrc.c $(ARCH)/hmlf.c $(CORE)
	$(CC) $(CFLAGS) -ffp-contract=off -I$(ARCH) -I$(NIC_SDK)/mlf -I$(NIC_SDK)/nrc -o $@ nic_proto.c nic_ingest.c $(ARCH)/hnrc.c $(ARCH)/hmlf.c $(CORE) test/test_ingest.c -lm

test/test_kronos: nic_kronos.c nic_kronos.h test/test_kronos.c
	$(CC) $(CFLAGS) -D_DEFAULT_SOURCE -o $@ nic_kronos.c test/test_kronos.c -lm

test/test_tree: nic_proto.c nic_sweep.c nic_tree.c nic_tree.h test/test_tree.c
	$(CC) $(CFLAGS) -o $@ nic_proto.c nic_sweep.c nic_tree.c test/test_tree.c

test/test_cmd: nic_cmd.c nic_cmd.h test/test_cmd.c $(ARCH)/session.c
	$(CC) $(CFLAGS) -ffp-contract=off -I$(ARCH) -I$(NIC_SDK)/mlf -I$(NIC_SDK)/nrc -o $@ nic_cmd.c $(ARCH)/session.c $(ARCH)/hmlf.c $(ARCH)/hnrc.c $(CORE) test/test_cmd.c -lm

test/test_uplink: nic_uplink.c nic_uplink.h test/test_uplink.c $(ARCH)/session.c
	$(CC) $(CFLAGS) -ffp-contract=off -I$(ARCH) -I$(NIC_SDK)/mlf -I$(NIC_SDK)/nrc -o $@ nic_uplink.c $(ARCH)/session.c $(ARCH)/hmlf.c $(ARCH)/hnrc.c $(CORE) test/test_uplink.c -lm

test/test_live: nic_live.c nic_live.h test/test_live.c $(ARCH)/session.c
	$(CC) $(CFLAGS) -ffp-contract=off -I$(ARCH) -I$(NIC_SDK)/mlf -I$(NIC_SDK)/nrc -o $@ nic_live.c $(ARCH)/session.c $(ARCH)/hmlf.c $(ARCH)/hnrc.c $(CORE) test/test_live.c -lm

test/test_cards: nic_cards.c nic_cards.h test/test_cards.c $(ARCH)/hmlf.c
	$(CC) $(CFLAGS) -ffp-contract=off -I$(ARCH) -I$(NIC_SDK)/mlf -I$(NIC_SDK)/nrc -o $@ nic_cards.c $(ARCH)/hmlf.c $(ARCH)/hnrc.c $(CORE) test/test_cards.c -lm

test/test_map: nic_map.c nic_map.h test/test_map.c $(ARCH)/hmlf.c
	$(CC) $(CFLAGS) -ffp-contract=off -I$(ARCH) -I$(NIC_SDK)/mlf -I$(NIC_SDK)/nrc -o $@ nic_map.c $(ARCH)/hmlf.c $(ARCH)/hnrc.c $(CORE) test/test_map.c -lm

test/test_settings: nic_settings.c nic_settings.h nic_cells.c nic_proto.c nic_load.c test/test_settings.c
	$(CC) $(CFLAGS) -o $@ nic_settings.c nic_cells.c nic_proto.c nic_load.c test/test_settings.c

test/test_mirror: nic_mirror.c nic_mirror.h nic_tree.h test/test_mirror.c
	$(CC) $(CFLAGS) -o $@ nic_mirror.c test/test_mirror.c

test/test_tunnel: nic_tunnel.c nic_tunnel.h test/test_tunnel.c
	$(CC) $(CFLAGS) -o $@ nic_tunnel.c test/test_tunnel.c

test/test_values: nic_values.c nic_values.h test/test_values.c
	$(CC) $(CFLAGS) -o $@ nic_values.c test/test_values.c

test/test_gatt: nic_gatt.c nic_gatt.h nic_cmd.c nic_tunnel.c nic_tunnel.h test/test_gatt.c $(ARCH)/session.c
	$(CC) $(CFLAGS) -ffp-contract=off -I$(ARCH) -I$(NIC_SDK)/mlf -I$(NIC_SDK)/nrc -o $@ nic_gatt.c nic_cmd.c nic_tunnel.c $(ARCH)/session.c $(ARCH)/hmlf.c $(ARCH)/hnrc.c $(CORE) test/test_gatt.c -lm

test/test_power: nic_power.c nic_power.h test/test_power.c
	$(CC) $(CFLAGS) -o $@ nic_power.c test/test_power.c

test/test_console: nic_console.c nic_console.h test/test_console.c
	$(CC) $(CFLAGS) -o $@ nic_console.c test/test_console.c

check: test/test_settings test/test_power test/test_console test/test_gatt test/test_values test/test_tunnel test/test_mirror test/test_map test/test_cards test/test_uplink test/test_live test/test_kronos test/test_tree test/test_cmd test/test_proto test/test_load test/test_card test/test_ingest test/test_cells test/test_sweep
	./test/test_proto
	./test/test_load
	./test/test_card
	./test/test_ingest
	./test/test_cells
	./test/test_sweep
	./test/test_cmd
	./test/test_tree
	./test/test_kronos
	./test/test_uplink
	./test/test_live
	./test/test_cards
	./test/test_map
	./test/test_settings ../..
	./test/test_mirror
	./test/test_tunnel
	./test/test_values
	./test/test_gatt
	./test/test_power
	./test/test_console

# the same sources for the MCUs: the H523's and H7A3's Cortex-M, the head's 32-bit RISC-V
cross:
	arm-none-eabi-gcc -mcpu=cortex-m33 -mthumb -mfloat-abi=hard -mfpu=fpv5-sp-d16 $(CFLAGS) -Os -c nic_proto.c -o /dev/null
	arm-none-eabi-gcc -mcpu=cortex-m33 -mthumb -mfloat-abi=hard -mfpu=fpv5-sp-d16 $(CFLAGS) -Os -c nic_load.c -o /dev/null
	riscv64-unknown-elf-gcc -march=rv32imafc_zicsr -mabi=ilp32f --specs=picolibc.specs $(CFLAGS) -Os -c nic_proto.c -o /dev/null
	riscv64-unknown-elf-gcc -march=rv32imafc_zicsr -mabi=ilp32f --specs=picolibc.specs $(CFLAGS) -Os -c nic_load.c -o /dev/null
	arm-none-eabi-gcc -mcpu=cortex-m33 -mthumb -mfloat-abi=hard -mfpu=fpv5-sp-d16 $(CFLAGS) -Os -c nic_card.c -o /dev/null
	arm-none-eabi-gcc -mcpu=cortex-m33 -mthumb -mfloat-abi=hard -mfpu=fpv5-sp-d16 $(CFLAGS) -Os -c nic_cells.c -o /dev/null
	arm-none-eabi-gcc -mcpu=cortex-m33 -mthumb -mfloat-abi=hard -mfpu=fpv5-sp-d16 $(CFLAGS) -Os -c nic_settings.c -o /dev/null
	arm-none-eabi-gcc -mcpu=cortex-m33 -mthumb -mfloat-abi=hard -mfpu=fpv5-sp-d16 $(CFLAGS) -Os -c nic_sweep.c -o /dev/null
	riscv64-unknown-elf-gcc -march=rv32imafc_zicsr -mabi=ilp32f --specs=picolibc.specs $(CFLAGS) -Os -I$(ARCH) -I$(NIC_SDK)/mlf -I$(NIC_SDK)/nrc -c nic_ingest.c -o /dev/null
	riscv64-unknown-elf-gcc -march=rv32imafc_zicsr -mabi=ilp32f --specs=picolibc.specs $(CFLAGS) -Os -I$(ARCH) -I$(NIC_SDK)/mlf -I$(NIC_SDK)/nrc -c nic_cmd.c -o /dev/null
	riscv64-unknown-elf-gcc -march=rv32imafc_zicsr -mabi=ilp32f --specs=picolibc.specs $(CFLAGS) -Os -I$(ARCH) -I$(NIC_SDK)/mlf -I$(NIC_SDK)/nrc -c nic_uplink.c -o /dev/null
	riscv64-unknown-elf-gcc -march=rv32imafc_zicsr -mabi=ilp32f --specs=picolibc.specs $(CFLAGS) -Os -I$(ARCH) -I$(NIC_SDK)/mlf -I$(NIC_SDK)/nrc -c nic_live.c -o /dev/null
	riscv64-unknown-elf-gcc -march=rv32imafc_zicsr -mabi=ilp32f --specs=picolibc.specs $(CFLAGS) -Os -I$(ARCH) -I$(NIC_SDK)/mlf -I$(NIC_SDK)/nrc -c nic_cards.c -o /dev/null
	riscv64-unknown-elf-gcc -march=rv32imafc_zicsr -mabi=ilp32f --specs=picolibc.specs $(CFLAGS) -Os -I$(ARCH) -I$(NIC_SDK)/mlf -I$(NIC_SDK)/nrc -c nic_map.c -o /dev/null
	riscv64-unknown-elf-gcc -march=rv32imafc_zicsr -mabi=ilp32f --specs=picolibc.specs $(CFLAGS) -Os -c nic_mirror.c -o /dev/null
	riscv64-unknown-elf-gcc -march=rv32imafc_zicsr -mabi=ilp32f --specs=picolibc.specs $(CFLAGS) -Os -c nic_tunnel.c -o /dev/null
	riscv64-unknown-elf-gcc -march=rv32imafc_zicsr -mabi=ilp32f --specs=picolibc.specs $(CFLAGS) -Os -c nic_values.c -o /dev/null
	riscv64-unknown-elf-gcc -march=rv32imafc_zicsr -mabi=ilp32f --specs=picolibc.specs $(CFLAGS) -Os -c nic_gatt.c -o /dev/null
	riscv64-unknown-elf-gcc -march=rv32imafc_zicsr -mabi=ilp32f --specs=picolibc.specs $(CFLAGS) -Os -c nic_power.c -o /dev/null
	riscv64-unknown-elf-gcc -march=rv32imafc_zicsr -mabi=ilp32f --specs=picolibc.specs $(CFLAGS) -Os -c nic_console.c -o /dev/null
	riscv64-unknown-elf-gcc -march=rv32imafc_zicsr -mabi=ilp32f --specs=picolibc.specs $(CFLAGS) -Os -c nic_tree.c -o /dev/null
	arm-none-eabi-gcc -mcpu=cortex-m33 -mthumb -mfloat-abi=hard -mfpu=fpv5-sp-d16 $(CFLAGS) -Os -c nic_kronos.c -o /dev/null

clean:
	rm -f test/test_settings test/test_proto test/test_load test/test_card test/test_ingest test/test_cells test/test_sweep test/test_cmd test/test_tree test/test_kronos test/test_uplink test/test_live test/test_cards test/test_map test/test_mirror test/test_tunnel test/test_values test/test_gatt test/test_power test/test_console

.PHONY: check cross clean
