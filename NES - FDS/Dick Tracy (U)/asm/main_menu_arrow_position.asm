org $F709
	JSR $EE9E
	LDA $12
	AND #$01
	STA $0303
	LDA #$00
	STA $0302
	LDA #$CC
	STA $0301
	LDX $0307
	LDA arrow_position_x,X
	STA $0300
	JSR $CA23
	RTS

arrow_position_x:
	db $2B  ; NEW GAME
	db $7A	; CONTINUE
