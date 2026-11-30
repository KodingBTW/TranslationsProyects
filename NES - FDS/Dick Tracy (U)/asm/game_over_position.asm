org $EEAE
	LDX #$00
	LDA #$02
	JSR $CE4C
	LDA #$30
	JSR $FB55
	LDA #$18
	LDY #$0A		; game text position add to x axis
	LDX #$53
	JSR $F7C4
	JSR $CD3C
	LDA #$B4
	STA $0309
	LDA #$00
	STA $030A
	LDA #$01
	STA $0307
	LDX #$82
	JSR $FEC0
	RTS
