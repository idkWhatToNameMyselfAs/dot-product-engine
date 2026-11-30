/*
Simple engine:
    simple, p = 1, 8 bit signed input
*/
module simple_engine (

);
endmodule

typedef logic signed [7:0] s8_vector;
typedef logic signed [15:0] s16_vector;
typedef logic signed [20:0] s21_vector;

module multiplier(
    //on each clock edge, a*b, assign to prod
    input logic clk, rst_n, en,
    input s8_vector a, b,
    output s16_vector prod
    //one cycle to latch a, b in, 1 more cycle to output prod -> 2 cycle latency
    //helps with timing since multiplication is expensive, still need testing, if meets timing for p = 16, can reduce extra flip flop
);
    s8_vector a_r, b_r;
    always_ff @( posedge clk or negedge rst_n ) begin
        if(!rst_n) begin
            prod <= 'd0;
            a_r <= 'd0;
            b_r <= 'd0; 
        end
        else if(en) begin
            a_r <= a;
            b_r <= b;
            prod <= s16_vector'(a_r * b_r);
        end
    end
endmodule

//generic adder tree, can be used for other projects/specs
module adder_tree #(
    parameter int N = 16, //number of inputs
    parameter int WI = 16, //input width
    parameter bit P = 0, //1 = register every level
    localparam int L = $clog2(N), //levels
    localparam int WO = WI + L //output vector width

)(
    input logic clk, rst_n, en,
    input s16_vector prod,
    output s21_vector sums
);

endmodule