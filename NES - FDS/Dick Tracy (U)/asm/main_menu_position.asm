org $F6DF
	LDA #$02
	JSR $FCAC
	LDX #$00
	LDA #$01
	JSR $CE4C
	LDA #$02
	JSR $FB55
	LDA #$19		; Position Y "Start"
	LDY #$07		; Position X "Start"
	LDX #$52
	JSR $F7C4
	LDA #$19		; Position Y "Continue"
	LDY #$11		; Position X "Continue"
	LDX #$51
	JSR $F7C4
	JSR $F709
	JSR $CD3C
	RTS
