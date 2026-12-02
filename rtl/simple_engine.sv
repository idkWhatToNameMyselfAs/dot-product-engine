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
    always_ff @( posedge clk) begin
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
    parameter bit P = 0, //1 = register every level, can turn on later if not meeting timing
    localparam int L = $clog2(N), //levels
    localparam int WO = WI + L //output vector width

)(
    input logic clk, rst_n, en,
    input logic [N*WI-1:0] in_data,
    output logic [WO-1:0] out_data
);
    //get 2d array from in_data
    logic signed [WO-1:0] lvl [0:L][0:N-1]
    for(genvar i = 0; i < N; i++) begin
        lvl[0][i] = WO'($signed(in_data[i*WI+:WI]));
    end

    for(genvar k= 0; k < L; k++) begin
        for(genvar i = 0; i < (N >> (k+1)); i++){ //half N each run
            logic signed [WO-1:0] s = lvl[k][2*i] + level[k][2*i+1];
            //if P, create a FF for every level, delay of log2n cycles for sum output
            if(P) begin
                logic signed [WO-1:0] q;
                always_ff @( posedge clk ) begin
                    if(!rst_n) q <= '0;
                    else if (en) q <= s;
                end
                assign lvl[k+1][i] = q;
            end
            else begin
                assign lvl[k+1][i] = s;
            end
        }
    end
    assign out_data = lvl[L][0];
endmodule

//accumultor
module accumulator #(
    parameter W_TREE = 16,
    parameter P = 16,
    parameter W_ACC = W_TREE + $clog2(16/P)
) (
    input logic clk, rst_n, en, first,
    input logic signed [W_TREE-1:0] tree_in,
    output logic signed [W_ACC -1 : 0] acc_out 
);
    //if first is high, load, otherwise, add
    always_ff @( posedge clk ) begin
        if(!rst_n) acc_out <= 'd0;
        else if(en) begin
            if(first) begin
                acc_out <= W_ACC'(tree_in);
            end
            else begin
                acc_out <= W_ACC'(tree_in) + acc_out;
            end
        end
    end
endmodule